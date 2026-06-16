import argparse
import json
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
    args = parser.parse_args()

    alg_dir = pathlib.Path(__file__).resolve().parent
    sys.path.insert(0, str(alg_dir))

    from myalgorithm import algorithm
    from utils import check_feasibility

    instance_files = _collect_instances(args.instance_dir, args.instance, args.limit)
    if not instance_files:
        print("No instance JSON files found.", file=sys.stderr)
        return 2

    n_ok = 0
    n_failed = 0
    objectives = []

    print("idx,file,feasible,stage,objective,obj1,obj2,obj3,elapsed_sec")
    for idx, inst_file in enumerate(instance_files, 1):
        with open(inst_file, "r", encoding="utf-8") as fh:
            prob_info = json.load(fh)

        t0 = time.time()
        try:
            solution = algorithm(prob_info, timelimit=args.timelimit)
            elapsed = time.time() - t0
            result = check_feasibility(prob_info, solution)
        except Exception as exc:
            elapsed = time.time() - t0
            n_failed += 1
            print(f"{idx},{inst_file.name},False,CRASH,{type(exc).__name__},,,,,{elapsed:.3f}")
            continue

        feasible = bool(result["feasible"])
        if feasible:
            n_ok += 1
            objectives.append(float(result["objective"]))
        else:
            n_failed += 1

        objective = result["objective"] if feasible else ""
        obj1 = result["obj1"] if feasible else ""
        obj2 = result["obj2"] if feasible else ""
        obj3 = result["obj3"] if feasible else ""
        print(
            f"{idx},{inst_file.name},{feasible},{result['stage']},"
            f"{objective},{obj1},{obj2},{obj3},{elapsed:.3f}"
        )

    avg_obj = sum(objectives) / len(objectives) if objectives else float("nan")
    print(f"summary,instances={len(instance_files)},feasible={n_ok},failed={n_failed},avg_objective={avg_obj:.3f}")
    return 0 if n_failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
