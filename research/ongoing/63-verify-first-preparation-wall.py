"""Cover the first further lower wall during the H(a,8) preparation."""
import argparse
from itertools import combinations
import json
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
CHECK = run_path(str(HERE / "62-replay-occupancy-sprints.py"))
S61, S56, RULES = (CHECK[k] for k in ("S61", "S56", "RULES"))
cell, deleted = CHECK["cell"], CHECK["deleted"]
describe = S56["describe"]
TARGET = ("H", 1, 8)
FALLBACKS = {
    (1, "d3", ("H", 1, 3)): (("H", 8, 2), ("H", 3, 6), ("H", 1, 1)),
    (1, "d3", ("H", 1, 4)): (("H", 8, 2), ("H", 3, 6), ("H", 1, 1)),
    (1, "d3", ("H", 2, 6)): (("H", 8, 2), ("V", 1, 3), ("H", 3, 5)),
    (1, "d3", ("V", 1, 4)): (("H", 8, 2), ("H", 3, 6), ("V", 1, 2)),
    (1, "d3", ("V", 8, 2)): (("V", 1, 3), ("H", 3, 6), ("H", 8, 1)),
    (5, "d4", ("H", 2, 6)): (("H", 8, 2), ("H", 3, 5)),
}


def first_wall_breaks():
    entry_a, entry_b, initial = S61["entry"]()
    assert TARGET in set(S61["upper_replies"](entry_a, entry_b, initial))
    original_layout = (*initial, TARGET)
    certificate = json.loads((HERE / "62-occupancy-sprints-check.json").read_text(encoding="utf-8-sig"))
    record, = (r for r in certificate["results"] if tuple(r["B_wall"]) == TARGET)
    candidates = tuple(map(tuple, record["candidate_walls"]))
    proof = record["result"]
    CHECK["replay_plan"](
        entry_a, entry_b, original_layout, candidates, proof, floor=7, limit=10, stock=8,
    )
    plan = {(mask, cell(b)): tuple(w) for mask, b, w in proof["preparation"]}
    pending = [(0, entry_b)]
    reached = set()
    breaks = {}
    counts = {"preparation_checkpoints": 0, "legal_lower_wall_replies": 0}
    while pending:
        key = mask, b = pending.pop()
        if key in reached or key not in plan:
            continue
        reached.add(key)
        counts["preparation_checkpoints"] += 1
        w = plan[key]
        next_mask = mask | (1 << candidates.index(w))
        layout = (*original_layout, *(v for i, v in enumerate(candidates) if next_mask & (1 << i)))
        unused = tuple(v for i, v in enumerate(candidates) if not next_mask & (1 << i))
        pending.extend((next_mask, p) for p in CHECK["open_neighbors"](b, deleted(layout)))
        for v, edges in RULES["EDGES"].items():
            if any(min(p[1], q[1]) >= 7 for p, q in edges):
                continue
            if not S56["can_place"](v, layout, (entry_a, b)):
                continue
            counts["legal_lower_wall_replies"] += 1
            after = (*layout, v)
            if not S61["augmented_routes"](after, unused, entry_a):
                breaks[next_mask, describe(b), v] = (after, unused)
    counts["augmentation_breaks"] = len(breaks)
    assert counts == {
        "preparation_checkpoints": 8, "legal_lower_wall_replies": 583, "augmentation_breaks": 39,
    }
    return entry_a, breaks, counts


def generate(path, a, breaks):
    solve = run_path(str(HERE / "62-verify-occupancy-sprints.py"))["solve"]
    repairs = []
    for key, (layout, unused) in sorted(breaks.items()):
        mask, b, _ = key
        if key in FALLBACKS:
            palettes = [FALLBACKS[key]]
        else:
            palettes = [
                palette for size in reversed(range(len(unused) + 1))
                for palette in combinations(unused, size)
            ]
        for palette in palettes:
            if S61["augmented_routes"](layout, palette, a):
                certificate = solve(a, cell(b), layout, 7, palette)
                if certificate is not None and certificate["max_total_A_turns"] + mask.bit_count() <= 10:
                    repairs.append({"entry": key, "candidates": palette, "result": certificate})
                    break
        else:
            raise AssertionError(f"No repair written for {key}")
    path.write_text(json.dumps(repairs, separators=(",", ":")), encoding="utf-8")


def replay(path, a, breaks, counts):
    seen = set()
    counts.update({"sprint_nodes_checked": 0, "repairs_using_new_candidates": 0,
                   "max_A_preparation_turns": 0, "max_finishing_half_turn": 0})
    for row in json.loads(path.read_text(encoding="utf-8-sig")):
        mask, b, wall = row["entry"]
        key = mask, b, tuple(wall)
        assert key in breaks and key not in seen
        seen.add(key)
        layout, unused = breaks[key]
        candidates = tuple(map(tuple, row["candidates"]))
        after_prefix = mask.bit_count()
        result = row["result"]
        _, _, sprint_count = CHECK["replay_plan"](
            a, cell(b), layout, candidates, result,
            floor=7, limit=10 - after_prefix, stock=8 - after_prefix,
        )
        counts["sprint_nodes_checked"] += sprint_count
        counts["repairs_using_new_candidates"] += int(not set(candidates).issubset(unused))
        prep, total = result["max_preparation_turns"], result["max_total_A_turns"]
        counts["max_A_preparation_turns"] = max(counts["max_A_preparation_turns"], after_prefix + prep)
        counts["max_finishing_half_turn"] = max(counts["max_finishing_half_turn"],
                                               19 + 2 * (after_prefix + total))
    assert seen == breaks.keys()
    assert counts["repairs_using_new_candidates"] == 6
    return counts


if __name__ == "__main__":
    arguments = argparse.ArgumentParser()
    arguments.add_argument("--generate", action="store_true")
    options = arguments.parse_args()
    path = HERE / "63-first-preparation-wall-certificate.json"
    a, breaks, counts = first_wall_breaks()
    if options.generate:
        generate(path, a, breaks)
    print(json.dumps(replay(path, a, breaks, counts), indent=2))
