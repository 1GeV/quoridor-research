"""Check the first additional lower-wall reply in the five slower roof branches."""
import argparse
from collections import Counter
import json
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
CHECK = run_path(str(HERE / "62-replay-occupancy-sprints.py"))
S61, S56, RULES = (CHECK[k] for k in ("S61", "S56", "RULES"))
cell, describe = S56["cell"], S56["describe"]
H = lambda x, y: ("H", x, y)
V = lambda x, y: ("V", x, y)
first_wall = H(6, 2)
slow_entries = (H(2, 8), *(V(x, 7) for x in range(3, 7)))
west_aisle = (H(8, 2), V(1, 3), V(1, 5))
west_aisle_shifted = (H(8, 2), V(1, 4), V(1, 6))
east_floor = (H(8, 1), H(6, 1), H(4, 1), H(2, 1), V(1, 3), V(1, 5))


def entry_cases():
    a, b, initial = S61["entry"]()
    stage62 = json.loads((HERE / "62-occupancy-sprints-check.json").read_text(encoding="utf-8-sig"))
    by_wall = {tuple(row["B_wall"]): row for row in stage62["results"]}
    cases = {}
    counts = Counter()
    for upper_wall in slow_entries:
        entry = (*initial, upper_wall)
        floor = 7 if upper_wall[0] == "H" else 6
        record = by_wall[upper_wall]
        candidates = tuple(map(tuple, record["candidate_walls"]))
        CHECK["replay_plan"](a, b, entry, candidates, record["result"], floor=floor, limit=14, stock=8)
        assert candidates[0] == first_wall and record["result"]["preparation"][0] == [0, "d3", list(first_wall)]
        assert S56["can_place"](first_wall, entry, (a, b))
        layout = (*entry, first_wall)
        unused = candidates[1:]
        for wall, edges in RULES["EDGES"].items():
            if any(min(p[1], q[1]) >= floor for p, q in edges):
                continue
            if not S56["can_place"](wall, layout, (a, b)):
                continue
            counts["legal_first_additional_lower_walls"] += 1
            actual = (*layout, wall)
            if not S61["augmented_routes"](actual, unused, a):
                cases[upper_wall, wall] = (actual, floor, unused)
        counts["pawn_replies_covered_by_stage_62"] += len(set(
            S56["movable"](b, a, S56["deleted"](layout))
        ))
    assert counts["legal_first_additional_lower_walls"] == 326
    assert len(cases) == 110
    return a, b, cases, counts


def candidate_lists(layout, wall, unused):
    chosen = {V(1, 2): west_aisle_shifted, V(8, 2): east_floor}
    for raw in (unused, chosen.get(wall, west_aisle), west_aisle_shifted,
                (*unused, V(1, 3)), (H(7, 2), H(8, 1), *unused[1:]), east_floor):
        compatible = []
        for w in raw:
            if RULES["compatible"](w, (*layout, *compatible)):
                compatible.append(w)
        yield tuple(compatible)


def generate(a, b, cases):
    solve = run_path(str(HERE / "62-verify-occupancy-sprints.py"))["solve"]
    reports = []
    for (upper_wall, wall), (layout, floor, unused) in sorted(cases.items()):
        for candidates in dict.fromkeys(candidate_lists(layout, wall, unused)):
            if not S61["augmented_routes"](layout, candidates, a):
                continue
            proof = solve(a, b, layout, floor, candidates, use_race_bound=False)
            if proof is not None and proof["max_total_A_turns"] <= 14:
                reports.append({"entry": [upper_wall, wall], "candidates": candidates, "proof": proof})
                break
        else:
            raise AssertionError((upper_wall, wall))
    return reports


def replay(a, b, cases, counts, certificate):
    checked = set()
    counts.update({"augmentation_breaks": 0, "sprint_nodes": 0, "max_repair_half_turn": 0})
    for row in certificate:
        key = tuple(map(tuple, row["entry"]))
        assert key in cases and key not in checked
        checked.add(key)
        layout, floor, _ = cases[key]
        proof = row["proof"]
        _, _, n = CHECK["replay_plan"](
            a, b, layout, tuple(map(tuple, row["candidates"])), proof,
            floor=floor, limit=14, stock=7,
        )
        counts["sprint_nodes"] += n
        counts["augmentation_breaks"] += 1
        counts["max_repair_half_turn"] = max(
            counts["max_repair_half_turn"], 21 + 2 * proof["max_total_A_turns"]
        )
    assert checked == cases.keys()
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--generate", action="store_true")
    args = parser.parse_args()
    a, b, cases, counts = entry_cases()
    path = HERE / "67-slow-entry-first-lower-certificate.json"
    if args.generate:
        path.write_text(json.dumps(generate(a, b, cases), separators=(",", ":")), encoding="utf-8")
    certificate = json.loads(path.read_text(encoding="utf-8-sig"))
    print(json.dumps(replay(a, b, cases, counts, certificate), indent=2))
