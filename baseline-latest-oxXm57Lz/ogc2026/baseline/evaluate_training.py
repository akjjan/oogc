import argparse
import concurrent.futures
import json
import os
import pathlib
import re
import sys
import time


def _natural_key(path):
    parts = re.split(r"(\d+)", path.name)
    return [int(part) if part.isdigit() else part for part in parts]


def _collect_instances(instance_dirs, instances, limit):
    files = []
    for item in instance_dirs or []:
        inst_dir = pathlib.Path(item)
        files.extend(sorted(inst_dir.glob("*.json"), key=_natural_key))
    for item in instances or []:
        files.append(pathlib.Path(item))
    if limit and limit > 0:
        return files[:limit]
    return files


def _resolve_workers(value, n_instances):
    raw = str(value).strip().lower()
    if raw in ("auto", "0"):
        cpu_count = os.cpu_count() or 1
        return max(1, min(n_instances, cpu_count))
    try:
        workers = int(raw)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(
            "--workers must be a positive integer, 0, or auto"
        ) from exc
    if workers < 1:
        raise argparse.ArgumentTypeError("--workers must be >= 1, 0, or auto")
    return max(1, min(n_instances, workers))


def _evaluate_one(args):
    idx, inst_file_text, timelimit, alg_dir_text = args
    inst_file = pathlib.Path(inst_file_text)
    alg_dir = pathlib.Path(alg_dir_text)
    if str(alg_dir) not in sys.path:
        sys.path.insert(0, str(alg_dir))

    from myalgorithm import algorithm
    from utils import check_feasibility

    t0 = time.time()
    try:
        with open(inst_file, "r", encoding="utf-8") as fh:
            prob_info = json.load(fh)
        solution = algorithm(prob_info, timelimit=timelimit)
        elapsed = time.time() - t0
        result = check_feasibility(prob_info, solution)
    except Exception as exc:
        elapsed = time.time() - t0
        return {
            "idx": idx,
            "file": inst_file.name,
            "feasible": False,
            "stage": "CRASH",
            "objective": type(exc).__name__,
            "obj1": "",
            "obj2": "",
            "obj3": "",
            "elapsed_sec": elapsed,
        }

    feasible = bool(result["feasible"])
    return {
        "idx": idx,
        "file": inst_file.name,
        "feasible": feasible,
        "stage": result["stage"],
        "objective": result["objective"] if feasible else "",
        "obj1": result["obj1"] if feasible else "",
        "obj2": result["obj2"] if feasible else "",
        "obj3": result["obj3"] if feasible else "",
        "elapsed_sec": elapsed,
    }


def _print_row(row):
    print(
        f"{row['idx']},{row['file']},{row['feasible']},{row['stage']},"
        f"{row['objective']},{row['obj1']},{row['obj2']},{row['obj3']},"
        f"{row['elapsed_sec']:.3f}"
    )


def main():
    parser = argparse.ArgumentParser(description="Evaluate myalgorithm.py on training instances.")
    parser.add_argument(
        "--instance-dir",
        action="append",
        default=[],
        help="Directory containing training instance JSON files. Can be repeated.",
    )
    parser.add_argument(
        "--instance",
        action="append",
        default=[],
        help="Single instance JSON file. Can be repeated.",
    )
    parser.add_argument(
        "--timelimit",
        type=float,
        default=60.0,
        help="Per-instance wall-clock time limit passed to algorithm().",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=0,
        help="Only evaluate the first N instances after sorting. 0 means all.",
    )
    parser.add_argument(
        "--workers",
        default="1",
        help=(
            "Number of instances to evaluate in parallel. Use 1 for serial, "
            "0 or auto to use the machine CPU count capped by instance count."
        ),
    )
    args = parser.parse_args()

    alg_dir = pathlib.Path(__file__).resolve().parent

    instance_files = _collect_instances(args.instance_dir, args.instance, args.limit)
    if not instance_files:
        print("No instance JSON files found.", file=sys.stderr)
        return 2

    try:
        workers = _resolve_workers(args.workers, len(instance_files))
    except argparse.ArgumentTypeError as exc:
        print(str(exc), file=sys.stderr)
        return 2

    n_ok = 0
    n_failed = 0
    objectives = []
    tasks = [
        (idx, str(inst_file), args.timelimit, str(alg_dir))
        for idx, inst_file in enumerate(instance_files, 1)
    ]

    print("idx,file,feasible,stage,objective,obj1,obj2,obj3,elapsed_sec")
    if workers == 1:
        rows = [_evaluate_one(task) for task in tasks]
    else:
        with concurrent.futures.ProcessPoolExecutor(max_workers=workers) as executor:
            rows = list(executor.map(_evaluate_one, tasks))

    for row in rows:
        if row["feasible"]:
            n_ok += 1
            objectives.append(float(row["objective"]))
        else:
            n_failed += 1
        _print_row(row)

    avg_obj = sum(objectives) / len(objectives) if objectives else float("nan")
    print(
        f"summary,instances={len(instance_files)},feasible={n_ok},"
        f"failed={n_failed},workers={workers},avg_objective={avg_obj:.3f}"
    )
    return 0 if n_failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
