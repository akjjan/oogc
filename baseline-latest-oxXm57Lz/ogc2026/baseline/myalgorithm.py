# myalgorithm.py
# Competition entry point.  Keep algorithm(prob_info, timelimit) unchanged.

import math
import random
import time


class _NullWriter:
    def write(self, _text):
        return 0

    def flush(self):
        return None


def _polygon_area(vertices):
    if len(vertices) < 3:
        return 0.0
    acc = 0.0
    for idx, (x1, y1) in enumerate(vertices):
        x2, y2 = vertices[(idx + 1) % len(vertices)]
        acc += x1 * y2 - x2 * y1
    return abs(acc) * 0.5


def _fits_integer_position(bay, bbox):
    lx0, ly0, lx1, ly1 = bbox
    return (
        math.ceil(-lx0) <= math.floor(bay["width"] - lx1)
        and math.ceil(-ly0) <= math.floor(bay["height"] - ly1)
    )


def _stable_seed(prob_info):
    name = str(prob_info.get("name", ""))
    seed = len(prob_info.get("blocks", [])) * 1009 + len(prob_info.get("bays", [])) * 917
    for idx, ch in enumerate(name):
        seed += (idx + 1) * ord(ch)
    return seed & 0xFFFFFFFF


def _orientation_stats(block_data):
    import baseline_greedy

    stats = []
    for orient_idx, orient_data in enumerate(block_data["shape"]):
        bbox = baseline_greedy._block_bbox(block_data, orient_idx)
        lx0, ly0, lx1, ly1 = bbox
        layers = orient_data["layers"]
        layer_area = sum(_polygon_area(layer) for layer in layers)
        stats.append({
            "orient_idx": orient_idx,
            "bbox": bbox,
            "width": max(0.0, lx1 - lx0),
            "height": max(0.0, ly1 - ly0),
            "bbox_area": max(1e-6, (lx1 - lx0) * (ly1 - ly0)),
            "layer_area": max(1e-6, layer_area),
            "layers": len(layers),
        })
    return stats


def _preprocess(prob_info):
    bays = prob_info["bays"]
    blocks = prob_info["blocks"]
    avg_bay_area = sum(b["width"] * b["height"] for b in bays) / max(1, len(bays))
    block_meta = []
    orientation_orders = {}

    for block_id, block_data in enumerate(blocks):
        stats = _orientation_stats(block_data)
        for item in stats:
            item["fit_count"] = sum(
                1 for bay in bays if _fits_integer_position(bay, item["bbox"])
            )

        orientation_orders[block_id] = [
            item["orient_idx"]
            for item in sorted(
                stats,
                key=lambda s: (-s["fit_count"], s["bbox_area"], s["height"], s["orient_idx"]),
            )
        ]

        best_bbox_area = min(item["bbox_area"] for item in stats)
        best_layer_area = min(item["layer_area"] for item in stats)
        fit_count = sum(item["fit_count"] for item in stats)
        max_layers = max(item["layers"] for item in stats)
        slack = (
            block_data["due_date"]
            - block_data["release_time"]
            - block_data["processing_time"]
        )
        prefs = block_data["bay_preferences"]
        ordered_prefs = sorted(prefs, reverse=True)
        pref_regret = ordered_prefs[0] - (ordered_prefs[1] if len(ordered_prefs) > 1 else 0)
        difficulty = (
            120.0 * best_bbox_area / max(1.0, avg_bay_area)
            + 80.0 * best_layer_area / max(1.0, avg_bay_area)
            + 4.0 * max_layers
            + 2.0 * block_data["processing_time"]
            + 200.0 / max(1, fit_count)
            + 3.0 * max(0, -slack)
        )

        block_meta.append({
            "release": block_data["release_time"],
            "due": block_data["due_date"],
            "proc": block_data["processing_time"],
            "workload": block_data["workload"],
            "slack": slack,
            "pref_regret": pref_regret,
            "difficulty": difficulty,
        })

    return block_meta, orientation_orders


def _build_orders(prob_info, block_meta, profile=None):
    blocks = prob_info["blocks"]
    n_blocks = len(blocks)
    base_seed = _stable_seed(prob_info)

    def order_by(key_func):
        return sorted(range(n_blocks), key=key_func)

    specs = [
        ("edd", order_by(lambda i: (
            block_meta[i]["due"],
            block_meta[i]["proc"],
            block_meta[i]["release"],
            -block_meta[i]["difficulty"],
            i,
        ))),
        ("slack", order_by(lambda i: (
            block_meta[i]["slack"],
            block_meta[i]["due"],
            -block_meta[i]["difficulty"],
            i,
        ))),
        ("difficulty", order_by(lambda i: (
            -block_meta[i]["difficulty"],
            block_meta[i]["slack"],
            block_meta[i]["due"],
            i,
        ))),
        ("release_edd", order_by(lambda i: (
            block_meta[i]["release"],
            block_meta[i]["due"],
            -block_meta[i]["difficulty"],
            i,
        ))),
        ("preference_regret", order_by(lambda i: (
            -block_meta[i]["pref_regret"],
            block_meta[i]["due"],
            block_meta[i]["slack"],
            i,
        ))),
    ]

    for offset in range(4):
        rng = random.Random(base_seed + offset * 7919)
        jitter_scale = max(1.0, n_blocks / 8.0)
        specs.append((
            f"randomized_{offset}",
            order_by(lambda i, r=rng: (
                block_meta[i]["due"] + r.uniform(-jitter_scale, jitter_scale),
                block_meta[i]["slack"] + r.uniform(-jitter_scale, jitter_scale),
                -block_meta[i]["difficulty"] + r.uniform(-1.0, 1.0),
                i,
            )),
        ))

    if profile is not None:
        family = profile["family"]
        hardness = profile["hardness"]
        preferred_names = {
            "small_dense": ["edd", "release_edd", "preference_regret", "randomized_0"],
            "medium_two_bay": ["edd", "release_edd", "difficulty", "randomized_0"],
            "multi_bay": ["edd", "preference_regret", "difficulty", "randomized_0"],
            "large_broad": ["edd", "release_edd", "difficulty"],
            "long_or_tall": ["edd", "release_edd", "preference_regret"],
            "medium": ["edd", "difficulty", "slack", "randomized_0"],
        }.get(family, ["edd", "difficulty", "slack", "randomized_0"])
        if hardness == "long_or_tall":
            preferred_names = ["edd", "release_edd", "preference_regret", "difficulty"]
        order_by_name = {name: order for name, order in specs}
        specs = [(name, order_by_name[name]) for name in preferred_names if name in order_by_name]

    unique = []
    seen = set()
    for name, order in specs:
        key = tuple(order)
        if key not in seen:
            seen.add(key)
            unique.append((name, order))
    return unique


def _better(candidate_result, incumbent_result):
    if incumbent_result is None:
        return True
    if candidate_result["feasible"] and not incumbent_result["feasible"]:
        return True
    if not candidate_result["feasible"]:
        if incumbent_result["feasible"]:
            return False
        return (
            candidate_result.get("stage", 0),
            -len(candidate_result.get("violations", [])),
        ) > (
            incumbent_result.get("stage", 0),
            -len(incumbent_result.get("violations", [])),
        )
    return candidate_result["objective"] < incumbent_result["objective"]


def _build_operations(assignments):
    buckets = {}
    for item in assignments:
        bid = item["block_id"]
        bay = item["bay_id"]
        entry = int(item["entry_time"])
        exit_time = int(item["exit_time"])
        buckets.setdefault(exit_time, []).append((0, bid, {
            "type": "EXIT",
            "block_id": bid,
            "bay_id": bay,
        }))
        buckets.setdefault(entry, []).append((1, bid, {
            "type": "ENTRY",
            "block_id": bid,
            "bay_id": bay,
            "x": int(item["x"]),
            "y": int(item["y"]),
            "orient_idx": int(item["orient_idx"]),
        }))

    operations = {}
    for time_key in sorted(buckets):
        operations[str(time_key)] = [
            op for _kind, _bid, op in sorted(buckets[time_key], key=lambda row: (row[0], row[1]))
        ]
    return operations


def _sequential_fallback(prob_info, block_meta, orientation_orders):
    import baseline_greedy

    bays = prob_info["bays"]
    blocks = prob_info["blocks"]
    weights = prob_info.get("weights", {})
    w1 = weights.get("w1", 1.0)
    w2 = weights.get("w2", 1.0)
    w3 = weights.get("w3", 1.0)

    bay_areas = [bay["width"] * bay["height"] for bay in bays]
    avg_area = sum(bay_areas) / max(1, len(bay_areas))
    bay_weights = [avg_area / area for area in bay_areas]
    bay_available = [0] * len(bays)
    bay_loads = [0.0] * len(bays)
    assignments = []

    block_order = sorted(
        range(len(blocks)),
        key=lambda i: (
            block_meta[i]["due"],
            block_meta[i]["slack"],
            -block_meta[i]["difficulty"],
            i,
        ),
    )

    for block_id in block_order:
        block_data = blocks[block_id]
        prefs = block_data["bay_preferences"]
        pref_best = max(prefs)
        best = None
        best_score = float("inf")

        for bay_id, bay in enumerate(bays):
            for orient_idx in orientation_orders.get(block_id, range(len(block_data["shape"]))):
                bbox = baseline_greedy._block_bbox(block_data, orient_idx)
                lx0, ly0, lx1, ly1 = bbox
                px_lo = math.ceil(-lx0)
                px_hi = math.floor(bay["width"] - lx1)
                py_lo = math.ceil(-ly0)
                py_hi = math.floor(bay["height"] - ly1)
                if px_lo > px_hi or py_lo > py_hi:
                    continue

                entry = max(int(block_data["release_time"]), int(bay_available[bay_id]))
                exit_time = entry + int(block_data["processing_time"])
                candidate_load = bay_loads[bay_id] + block_data["workload"]
                imbalance = max(
                    (
                        abs(
                            bay_weights[bay_id] * candidate_load
                            - bay_weights[other] * bay_loads[other]
                        )
                        for other in range(len(bays))
                        if other != bay_id
                    ),
                    default=0.0,
                )
                score = (
                    w1 * max(0, exit_time - int(block_data["due_date"]))
                    + w2 * imbalance
                    + w3 * (pref_best - prefs[bay_id])
                    + 1e-3 * exit_time
                )
                if score < best_score:
                    best_score = score
                    best = {
                        "block_id": block_id,
                        "bay_id": bay_id,
                        "x": max(0, px_lo),
                        "y": max(0, py_lo),
                        "orient_idx": orient_idx,
                        "entry_time": entry,
                        "exit_time": exit_time,
                    }

        if best is None:
            raise RuntimeError(f"block {block_id} has no legal fallback placement")

        assignments.append(best)
        bay_available[best["bay_id"]] = best["exit_time"]
        bay_loads[best["bay_id"]] += block_data["workload"]

    return {"operations": _build_operations(assignments)}


def _extract_assignments(solution):
    assignments = {}
    operations = solution.get("operations", {})

    def time_key(value):
        try:
            return int(value)
        except Exception:
            return 0

    for key in sorted(operations, key=time_key):
        t = time_key(key)
        for op in operations[key]:
            block_id = int(op["block_id"])
            item = assignments.setdefault(block_id, {"block_id": block_id})
            if op["type"] == "ENTRY":
                item.update({
                    "bay_id": int(op["bay_id"]),
                    "x": int(op["x"]),
                    "y": int(op["y"]),
                    "orient_idx": int(op["orient_idx"]),
                    "entry_time": t,
                })
            elif op["type"] == "EXIT":
                item["bay_id"] = int(op["bay_id"])
                item["exit_time"] = t

    required = ("bay_id", "x", "y", "orient_idx", "entry_time", "exit_time")
    for item in assignments.values():
        if any(name not in item for name in required):
            return None
    return assignments


def _minimum_valid_position(block_data, bay, orient_idx):
    import baseline_greedy

    lx0, ly0, lx1, ly1 = baseline_greedy._block_bbox(block_data, orient_idx)
    px_lo = math.ceil(-lx0)
    px_hi = math.floor(bay["width"] - lx1)
    py_lo = math.ceil(-ly0)
    py_hi = math.floor(bay["height"] - ly1)
    if px_lo > px_hi or py_lo > py_hi:
        return None
    return max(0, px_lo), max(0, py_lo)


def _bay_schedules_from_assignments(assignments, n_bays, skip_block_id=None):
    schedules = [[] for _ in range(n_bays)]
    for block_id, item in assignments.items():
        if block_id == skip_block_id:
            continue
        schedules[item["bay_id"]].append((item["entry_time"], item["exit_time"]))
    for schedule in schedules:
        schedule.sort()
    return schedules


def _solution_from_assignments(assignments):
    return {
        "operations": _build_operations(
            [assignments[block_id] for block_id in sorted(assignments)]
        )
    }


def _tardy_repair_limits(profile, remaining_time):
    if remaining_time < 2.0:
        return 0, 0, 0

    family = profile["family"]
    if family in ("large_broad", "long_or_tall"):
        max_blocks, max_checks, candidates_per_block = 8, 18, 3
    elif family in ("multi_bay", "medium_two_bay"):
        max_blocks, max_checks, candidates_per_block = 5, 12, 3
    else:
        max_blocks, max_checks, candidates_per_block = 3, 8, 2

    if remaining_time < 6.0:
        max_blocks = min(max_blocks, 3)
        max_checks = min(max_checks, 6)
    return max_blocks, max_checks, candidates_per_block


def _improve_tardy_empty_windows(
    prob_info,
    solution,
    result,
    orientation_orders,
    profile,
    deadline,
    check_feasibility,
):
    if result is None or not result.get("feasible"):
        return solution, result

    assignments = _extract_assignments(solution)
    blocks = prob_info["blocks"]
    bays = prob_info["bays"]
    if assignments is None or len(assignments) != len(blocks):
        return solution, result

    remaining = deadline - time.time()
    max_blocks, max_checks, candidates_per_block = _tardy_repair_limits(profile, remaining)
    if max_blocks <= 0 or max_checks <= 0:
        return solution, result

    import baseline_greedy

    weights = prob_info.get("weights", {})
    w1 = weights.get("w1", 1.0)
    w3 = weights.get("w3", 1.0)
    checks = 0

    tardy_blocks = []
    for block_id, item in assignments.items():
        due = int(blocks[block_id]["due_date"])
        tardiness = max(0, int(item["exit_time"]) - due)
        if tardiness > 0:
            tardy_blocks.append((w1 * tardiness, tardiness, item["exit_time"], block_id))
    tardy_blocks.sort(reverse=True)
    if not tardy_blocks:
        return solution, result

    for _weighted_tardy, _tardiness, _exit_time, block_id in tardy_blocks[:max_blocks]:
        if checks >= max_checks or time.time() >= deadline - 0.8:
            break

        old_item = assignments[block_id]
        block_data = blocks[block_id]
        release = int(block_data["release_time"])
        due = int(block_data["due_date"])
        proc = int(block_data["processing_time"])
        old_exit = int(old_item["exit_time"])
        prefs = block_data["bay_preferences"]
        pref_best = max(prefs)
        schedules = _bay_schedules_from_assignments(assignments, len(bays), block_id)
        candidates = []

        for bay_id, bay in enumerate(bays):
            orient_order = orientation_orders.get(block_id, range(len(block_data["shape"])))
            for orient_idx in orient_order[:3]:
                pos = _minimum_valid_position(block_data, bay, orient_idx)
                if pos is None:
                    continue

                entry = baseline_greedy._empty_bay_entry(schedules[bay_id], release, proc)
                exit_time = entry + proc
                if exit_time >= old_exit:
                    continue

                pref_penalty = pref_best - prefs[bay_id]
                quick_score = (
                    w1 * max(0, exit_time - due)
                    + w3 * pref_penalty
                    + 1e-3 * exit_time
                )
                candidates.append((
                    quick_score,
                    exit_time,
                    entry,
                    bay_id,
                    orient_idx,
                    pos[0],
                    pos[1],
                ))

        accepted = False
        for _score, exit_time, entry, bay_id, orient_idx, x, y in sorted(candidates)[:candidates_per_block]:
            if checks >= max_checks or time.time() >= deadline - 0.8:
                break

            trial_assignments = dict(assignments)
            trial_assignments[block_id] = {
                "block_id": block_id,
                "bay_id": bay_id,
                "x": x,
                "y": y,
                "orient_idx": orient_idx,
                "entry_time": entry,
                "exit_time": exit_time,
            }
            trial_solution = _solution_from_assignments(trial_assignments)
            checks += 1

            try:
                trial_result = check_feasibility(prob_info, trial_solution)
            except Exception:
                continue

            if _better(trial_result, result):
                assignments = trial_assignments
                solution = trial_solution
                result = trial_result
                accepted = True
                break

        if accepted:
            tardy_blocks = []
            for candidate_id, item in assignments.items():
                due = int(blocks[candidate_id]["due_date"])
                tardiness = max(0, int(item["exit_time"]) - due)
                if tardiness > 0:
                    tardy_blocks.append((
                        w1 * tardiness,
                        tardiness,
                        item["exit_time"],
                        candidate_id,
                    ))
            tardy_blocks.sort(reverse=True)

    return solution, result


def _weighted_tardy_blocks(assignments, blocks, w1):
    items = []
    for block_id, item in assignments.items():
        due = int(blocks[block_id]["due_date"])
        tardiness = max(0, int(item["exit_time"]) - due)
        if tardiness > 0:
            items.append((w1 * tardiness, tardiness, int(item["exit_time"]), block_id))
    items.sort(reverse=True)
    return items


def _build_reinsert_state(prob_info, assignments, removed_ids):
    import baseline_greedy

    bays = [baseline_greedy.Bay.from_dict(data, idx) for idx, data in enumerate(prob_info["bays"])]
    blocks = prob_info["blocks"]
    bay_rows = [[] for _ in bays]
    bay_loads = [0.0] * len(bays)
    base_assignments = {}

    for block_id, item in assignments.items():
        if block_id in removed_ids:
            continue
        copied = dict(item)
        base_assignments[block_id] = copied
        bay_id = copied["bay_id"]
        block_obj = baseline_greedy.Block(
            block_id=block_id,
            block_data=blocks[block_id],
            x=copied["x"],
            y=copied["y"],
            orient_idx=copied["orient_idx"],
        )
        bay_rows[bay_id].append((copied["entry_time"], copied["exit_time"], block_id, block_obj))
        bay_loads[bay_id] += blocks[block_id]["workload"]

    bay_placed = []
    bay_schedule = []
    for rows in bay_rows:
        rows.sort(key=lambda row: (row[0], row[1], row[2]))
        bay_schedule.append([(entry, exit_time) for entry, exit_time, _bid, _block in rows])
        bay_placed.append([block for _entry, _exit_time, _bid, block in rows])

    return bays, bay_placed, bay_schedule, bay_loads, base_assignments


def _reinsert_limits(profile, remaining_time):
    if remaining_time < 4.0:
        return 0, 0, 0

    family = profile["family"]
    if family in ("large_broad", "long_or_tall"):
        max_primary, max_checks, max_neighbors = 5, 12, 2
    elif family in ("multi_bay", "medium_two_bay"):
        max_primary, max_checks, max_neighbors = 4, 9, 1
    elif family == "medium":
        max_primary, max_checks, max_neighbors = 3, 6, 1
    else:
        max_primary, max_checks, max_neighbors = 1, 3, 1

    if remaining_time < 8.0:
        max_primary = min(max_primary, 2)
        max_checks = min(max_checks, 5)
        max_neighbors = 0
    elif remaining_time < 18.0:
        max_primary = min(max_primary, 3)
        max_checks = min(max_checks, 7)
        max_neighbors = 0
    elif remaining_time < 35.0:
        max_neighbors = min(max_neighbors, 1)

    return max_primary, max_checks, max_neighbors


def _displacement_neighbors(assignments, block_meta, blocks, primary_id, w1, max_neighbors):
    primary = assignments[primary_id]
    primary_release = int(blocks[primary_id]["release_time"])
    primary_exit = int(primary["exit_time"])
    primary_bay = primary["bay_id"]
    candidates = []

    for other_id, item in assignments.items():
        if other_id == primary_id or item["bay_id"] != primary_bay:
            continue
        if item["exit_time"] <= primary_release or item["entry_time"] >= primary_exit:
            continue

        due = int(blocks[other_id]["due_date"])
        tardiness = max(0, int(item["exit_time"]) - due)
        priority = w1 * tardiness
        candidates.append((
            priority,
            -int(block_meta[other_id]["due"]),
            int(block_meta[other_id]["proc"]),
            other_id,
        ))

    candidates.sort()
    return [other_id for _priority, _neg_due, _proc, other_id in candidates[:max_neighbors]]


def _reinsert_orders(primary_id, neighbor_ids, block_meta):
    variants = [[primary_id]]
    if neighbor_ids:
        variants.append([primary_id, neighbor_ids[0]])
    if len(neighbor_ids) >= 2:
        variants.append([primary_id, neighbor_ids[0], neighbor_ids[1]])

    unique = []
    seen = set()
    for order in variants:
        tail = sorted(
            [block_id for block_id in order if block_id != primary_id],
            key=lambda i: (
                block_meta[i]["due"],
                block_meta[i]["slack"],
                -block_meta[i]["difficulty"],
                i,
            ),
        )
        key = tuple([primary_id] + tail)
        if key not in seen:
            seen.add(key)
            unique.append(list(key))
    return unique


def _improve_tardy_reinsert(
    prob_info,
    solution,
    result,
    block_meta,
    orientation_orders,
    profile,
    deadline,
    check_feasibility,
):
    if result is None or not result.get("feasible"):
        return solution, result

    if profile.get("timelimit", 0.0) < 90.0:
        return solution, result

    assignments = _extract_assignments(solution)
    blocks = prob_info["blocks"]
    if assignments is None or len(assignments) != len(blocks):
        return solution, result

    remaining = deadline - time.time()
    if remaining < 25.0:
        return solution, result

    max_primary, max_checks, max_neighbors = _reinsert_limits(profile, remaining)
    if max_primary <= 0 or max_checks <= 0:
        return solution, result

    import baseline_greedy

    weights = prob_info.get("weights", {})
    w1 = weights.get("w1", 1.0)
    w2 = weights.get("w2", 1.0)
    w3 = weights.get("w3", 1.0)
    avg_proc = profile.get("avg_proc", 0.0)
    avg_layers = profile.get("avg_layers", 0.0)
    search_strategy = baseline_greedy._search_strategy(
        len(prob_info["bays"]),
        len(blocks),
        max(5.0, remaining),
        avg_proc,
        avg_layers,
    )
    max_candidates = max(10, min(36, search_strategy["max_candidates"]))
    exit_time_weight = search_strategy["exit_time_weight"]
    checks = 0

    primary_blocks = _weighted_tardy_blocks(assignments, blocks, w1)
    for _weighted_tardy, _tardiness, _exit_time, primary_id in primary_blocks[:max_primary]:
        if checks >= max_checks or time.time() >= deadline - 1.2:
            break

        neighbors = _displacement_neighbors(
            assignments,
            block_meta,
            blocks,
            primary_id,
            w1,
            max_neighbors,
        )
        for reinsert_order in _reinsert_orders(primary_id, neighbors, block_meta):
            if checks >= max_checks or time.time() >= deadline - 1.2:
                break

            removed_ids = set(reinsert_order)
            try:
                bays, bay_placed, bay_schedule, bay_loads, base_assignments = _build_reinsert_state(
                    prob_info,
                    assignments,
                    removed_ids,
                )
                placed = baseline_greedy._place_blocks(
                    reinsert_order,
                    blocks,
                    bays,
                    bay_placed,
                    bay_schedule,
                    bay_loads,
                    w1,
                    w2,
                    w3,
                    forced_ids=set(),
                    orientation_orders=orientation_orders,
                    max_candidates=max_candidates,
                    phase_deadline=deadline - 0.8,
                    exit_time_weight=exit_time_weight,
                    prev_assignments=assignments,
                    log_interval=0,
                )
            except Exception:
                continue

            trial_assignments = dict(base_assignments)
            for block_id, item in placed.items():
                trial_assignments[block_id] = item
            if len(trial_assignments) != len(blocks):
                continue

            trial_solution = _solution_from_assignments(trial_assignments)
            checks += 1
            try:
                trial_result = check_feasibility(prob_info, trial_solution)
            except Exception:
                continue

            if _better(trial_result, result):
                assignments = trial_assignments
                solution = trial_solution
                result = trial_result
                break

    return solution, result


def _profile_instance(prob_info, block_meta):
    n_bays = len(prob_info.get("bays", []))
    n_blocks = len(prob_info.get("blocks", []))
    avg_proc = sum(item["proc"] for item in block_meta) / max(1, n_blocks)
    avg_layers = 0.0
    blocks = prob_info.get("blocks", [])
    if blocks:
        avg_layers = sum(
            max(len(orient["layers"]) for orient in block["shape"])
            for block in blocks
        ) / len(blocks)

    long_or_tall = avg_proc >= 18 or avg_layers >= 2.5

    if long_or_tall and n_blocks >= 180:
        family = "long_or_tall"
    elif n_blocks <= 110 and n_bays <= 2:
        family = "small_dense"
    elif n_bays <= 2:
        family = "medium_two_bay"
    elif n_blocks >= 220 or n_bays >= 4:
        family = "large_broad"
    elif n_bays >= 3:
        family = "multi_bay"
    else:
        family = "medium"

    if long_or_tall:
        hardness = "long_or_tall"
    elif n_blocks >= 180 or n_bays >= 4:
        hardness = "broad"
    else:
        hardness = "standard"

    return {
        "family": family,
        "hardness": hardness,
        "n_bays": n_bays,
        "n_blocks": n_blocks,
        "avg_proc": avg_proc,
        "avg_layers": avg_layers,
    }


def _strategy_for_profile(profile, timelimit):
    if timelimit < 20:
        max_starts = 0
    elif timelimit < 60:
        max_starts = 1
    elif timelimit < 180:
        max_starts = 2 if profile["family"] in ("small_dense", "medium", "medium_two_bay") else 1
    else:
        max_starts = 4 if profile["family"] in ("small_dense", "medium", "medium_two_bay") else 2

    min_first_start = 12.0 if timelimit < 45 else 35.0
    if profile["family"] == "small_dense":
        stop_fraction = 0.92
    elif profile["family"] in ("large_broad", "long_or_tall"):
        stop_fraction = 0.78
    else:
        stop_fraction = 0.84

    return {
        "max_starts": max_starts,
        "min_first_start": min_first_start,
        "stop_fraction": stop_fraction,
    }


def algorithm(prob_info, timelimit=60):
    """
    Multi-start wrapper around the feasibility-first greedy kernel.

    The wrapper follows the official engineering route:
      * preprocess block orientation size/difficulty,
      * try several block orders (EDD, slack, hard-first, preference regret),
      * let the greedy kernel enumerate bays/orientations/candidate points,
      * validate every completed start with utils.check_feasibility,
      * return the best feasible solution found before the time guard.
    """
    import contextlib
    import baseline_greedy
    from utils import check_feasibility

    start = time.time()
    limit = max(1.0, float(timelimit or 60))
    deadline = start + limit * 0.97

    block_meta, orientation_orders = _preprocess(prob_info)
    profile = _profile_instance(prob_info, block_meta)
    profile["timelimit"] = limit
    strategy = _strategy_for_profile(profile, limit)
    order_specs = _build_orders(prob_info, block_meta, profile)[:strategy["max_starts"]]

    fallback_solution = _sequential_fallback(prob_info, block_meta, orientation_orders)
    fallback_result = check_feasibility(prob_info, fallback_solution)

    best_solution = fallback_solution
    best_result = fallback_result
    last_solution = None
    avg_start_elapsed = None

    for _name, block_order in order_specs:
        remaining = deadline - time.time()
        if remaining <= 0.5:
            break
        if avg_start_elapsed is None and remaining < strategy["min_first_start"]:
            break
        if avg_start_elapsed is not None and remaining < avg_start_elapsed * 1.20 + 2.0:
            break

        if time.time() - start > limit * strategy["stop_fraction"]:
            break

        run_budget = max(1.0, remaining)
        start_one = time.time()
        try:
            with contextlib.redirect_stdout(_NullWriter()):
                solution = baseline_greedy.greedyalgorithm(
                    prob_info,
                    run_budget,
                    repair_mode="greedy",
                    block_order=block_order,
                    orientation_orders=orientation_orders,
                )
            result = check_feasibility(prob_info, solution)
        except Exception:
            continue

        elapsed_one = time.time() - start_one
        if avg_start_elapsed is None:
            avg_start_elapsed = elapsed_one
        else:
            avg_start_elapsed = 0.65 * avg_start_elapsed + 0.35 * elapsed_one

        last_solution = solution
        if _better(result, best_result):
            best_solution = solution
            best_result = result

        if time.time() >= deadline:
            break

    if best_solution is not None:
        best_solution, best_result = _improve_tardy_empty_windows(
            prob_info,
            best_solution,
            best_result,
            orientation_orders,
            profile,
            deadline,
            check_feasibility,
        )
        best_solution, best_result = _improve_tardy_reinsert(
            prob_info,
            best_solution,
            best_result,
            block_meta,
            orientation_orders,
            profile,
            deadline,
            check_feasibility,
        )
        return best_solution
    if last_solution is not None:
        return last_solution

    # Last-resort fallback keeps the submission from returning an empty result
    # if preprocessing or a custom order unexpectedly fails.
    return baseline_greedy.greedyalgorithm(
        prob_info,
        max(1.0, deadline - time.time()),
        repair_mode="greedy",
    )
