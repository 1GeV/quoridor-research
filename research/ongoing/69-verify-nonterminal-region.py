"""Check the west-aisle reply to V(h,2) and its next lower walls."""
import argparse
from collections import Counter
import json
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
S67 = run_path(str(HERE / "67-verify-slow-entry-first-lower.py"))
CHECK, S61, S56, RULES = (S67[k] for k in ("CHECK", "S61", "S56", "RULES"))
H, V = S67["H"], S67["V"]
before = S67["first_wall"]
east_floor = (H(8, 1), H(6, 1), H(4, 1), H(2, 1))
west_floor = (H(1, 1), H(3, 1), H(5, 1), H(7, 1))
aisle = (V(1, 3), V(1, 5))
palette = (*aisle, *east_floor)
families = (
    palette, (*aisle, *west_floor), (V(1, 2), V(1, 4), V(1, 6), *east_floor),
    (*aisle, V(8, 4), V(7, 3), *east_floor),
)
deleted, distance = S56["deleted"], S56["goal_distance"]


def region(layout, start):
    """Ordinary nonterminal reachability before hypothetical A walls."""
    closed = deleted(layout)
    pending = [start]
    reached = {start}
    for vertex in pending:
        for neighbor in CHECK["open_neighbors"](vertex, closed):
            if neighbor[1] > 1 and neighbor not in reached:
                pending.append(neighbor)
                reached.add(neighbor)
    return reached


def region_check(b):
    def check(layout, candidates, a):
        augmented = list(layout)
        for wall in candidates:
            if not RULES["compatible"](wall, augmented):
                return False
            augmented.append(wall)
        closed = deleted(augmented)
        return distance(a, 9, closed) is not None and all(
            distance(q, 1, closed) is not None for q in region(layout, b) if q[1] <= 6
        )
    return check


def choices(layout):
    for family in families:
        used = []
        for wall in family:
            if RULES["compatible"](wall, (*layout, *used)):
                used.append(wall)
        yield tuple(used)


def second_breaks(a, b, layout, floor, base, stats):
    check = region_check(b)
    CHECK["replay_plan"](
        a, b, layout, palette, base, floor=floor, limit=14, stock=7, check_augmentation=check,
    )
    first_mask, first_square, first_wall = base["preparation"][0]
    assert (first_mask, first_square, tuple(first_wall)) == (0, "d3", aisle[0])
    after = (*layout, aisle[0])
    breaks = {}
    for wall, edges in RULES["EDGES"].items():
        if any(min(p[1], q[1]) >= floor for p, q in edges):
            continue
        if not S56["can_place"](wall, after, (a, b)):
            continue
        stats["second_lower_wall_replies"] += 1
        new = (*after, wall)
        if not check(new, palette[1:], a):
            breaks[wall] = new
        elif not S61["augmented_routes"](new, palette[1:], a):
            stats["strict_region_savings"] += 1
            assert wall == H(8, 3)
            reached = region(new, b)
            assert all((9, row) not in reached for row in (2, 3))
            augmented = deleted((*new, *palette[1:]))
            assert distance((9, 2), 1, augmented) is None
    return breaks


def run(make_certificate):
    path = HERE / "69-nonterminal-region-certificate.json"
    certificate = [] if make_certificate else json.loads(path.read_text(encoding="utf-8-sig"))
    records = {tuple(item["entry"]): item for item in certificate}
    assert len(records) == len(certificate)
    a, b, prefix = S61["entry"]()
    solve = None
    if make_certificate:
        solve = run_path(str(HERE / "62-verify-occupancy-sprints.py"))["solve"]
    check = region_check(b)
    stats = Counter()
    for entry in S67["slow_entries"]:
        floor = 7 if entry[0] == "H" else 6
        layout = (*prefix, entry, before, V(8, 2))
        assert S56["can_place"](before, layout[:-2], (a, b))
        assert S56["can_place"](V(8, 2), layout[:-1], (a, b))
        if make_certificate:
            base = solve(a, b, layout, floor, palette, use_race_bound=False, check_augmentation=check)
            assert base is not None
            records[entry] = {"entry": entry, "base": base, "repairs": []}
            certificate.append(records[entry])
        item = records[entry]
        breaks = second_breaks(a, b, layout, floor, item["base"], stats)
        if make_certificate:
            for wall, new in sorted(breaks.items()):
                for candidate in dict.fromkeys(choices(new)):
                    if not check(new, candidate, a):
                        continue
                    proof = solve(a, b, new, floor, candidate,
                                  use_race_bound=False, check_augmentation=check)
                    if proof is not None and proof["max_preparation_turns"] <= 6:
                        item["repairs"].append({"wall": wall, "candidate": candidate, "proof": proof})
                        break
                else:
                    raise AssertionError((entry, wall))
        covered = set()
        for repair in item["repairs"]:
            wall = tuple(repair["wall"])
            assert wall in breaks and wall not in covered
            covered.add(wall)
            proof = repair["proof"]
            _, _, size = CHECK["replay_plan"](
                a, b, breaks[wall], tuple(map(tuple, repair["candidate"])), proof,
                floor=floor, limit=15, stock=6, check_augmentation=check,
            )
            stats["repairs"] += 1
            stats["repair_sprint_nodes"] += size
            stats["max_repair_finishing_half_turn"] = max(
                stats["max_repair_finishing_half_turn"], 23 + 2 * proof["max_total_A_turns"]
            )
        assert covered == breaks.keys()
    assert records.keys() == set(S67["slow_entries"])
    assert stats["strict_region_savings"] == 5
    if make_certificate:
        path.write_text(json.dumps(certificate, separators=(",", ":")), encoding="utf-8")
    return {"entries": len(records), **stats}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--generate", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.generate), indent=2))
