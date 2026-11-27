"""Replay a shorter west-aisle preparation and cover a first later lower wall."""
import argparse
from collections import Counter
import json
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
STAGE67 = run_path(str(HERE / "67-verify-slow-entry-first-lower.py"))
CHECK, S61, S56, RULES = (STAGE67[key] for key in ("CHECK", "S61", "S56", "RULES"))
cell, describe, H, V = (STAGE67[key] for key in ("cell", "describe", "H", "V"))
candidates = (STAGE67["first_wall"], *STAGE67["west_aisle"])
floor_barrier = (H(1, 1), H(3, 1), H(5, 1), H(7, 1))
slow_entries = STAGE67["slow_entries"]


def late_first_walls(a, b, initial, upper_wall, proof, stats):
    layout = (*initial, upper_wall)
    floor = 7 if upper_wall[0] == "H" else 6
    CHECK["replay_plan"](a, b, layout, candidates, proof, floor=floor, limit=12, stock=8)
    plan = {(mask, cell(square)): tuple(w) for mask, square, w in proof["preparation"]}
    pending = [(0, b)]
    assert plan[(0, b)] == candidates[0]
    seen = set()
    late_breaks = {}
    while pending:
        key = mask, defender = pending.pop()
        if key in seen or key not in plan:
            continue
        seen.add(key)
        next_mask = mask | (1 << candidates.index(plan[key]))
        installed = tuple(w for i, w in enumerate(candidates) if next_mask & (1 << i))
        unused = tuple(w for i, w in enumerate(candidates) if not next_mask & (1 << i))
        after = (*layout, *installed)
        pending.extend((next_mask, q) for q in CHECK["open_neighbors"](defender, S56["deleted"](after)))
        if not mask:
            continue  # Stage 67 covers every reply to the first preparation wall.
        stats["later_preparation_checkpoints"] += 1
        for w, edges in RULES["EDGES"].items():
            if any(min(p[1], q[1]) >= floor for p, q in edges):
                continue
            if not S56["can_place"](w, after, (a, defender)):
                continue
            stats["legal_first_later_wall_replies"] += 1
            actual = (*after, w)
            if not S61["augmented_routes"](actual, unused, a):
                late_breaks[next_mask, describe(defender), w] = (actual, unused)
    return late_breaks


def generate_repairs(a, floor, late_breaks, solve):
    repairs = []
    for key, (layout, unused) in sorted(late_breaks.items()):
        mask, b, attacked = key
        choices = (
            *STAGE67["candidate_lists"](layout, attacked, unused),
            floor_barrier, *( (*floor_barrier, V(2, row)) for row in (3, 4, 5) ),
        )
        for replacement in dict.fromkeys(choices):
            if not S61["augmented_routes"](layout, replacement, a):
                continue
            p = solve(a, cell(b), layout, floor, replacement, use_race_bound=False)
            if p is not None and p["max_preparation_turns"] + mask.bit_count() <= 8:
                repairs.append({"key": key, "candidates": replacement, "proof": p})
                break
        else:
            raise AssertionError((key, floor))
    return repairs


def run(make_certificate=False):
    a, b, initial = S61["entry"]()
    path = HERE / "68-west-aisle-preparation-certificate.json"
    certificate = [] if make_certificate else json.loads(path.read_text(encoding="utf-8-sig"))
    by_entry = {tuple(item["upper_wall"]): item for item in certificate}
    assert len(by_entry) == len(certificate)
    solve = None
    if make_certificate:
        solve = run_path(str(HERE / "62-verify-occupancy-sprints.py"))["solve"]
    stats = Counter()
    for upper_wall in slow_entries:
        floor = 7 if upper_wall[0] == "H" else 6
        if make_certificate:
            base = solve(a, b, (*initial, upper_wall), floor, candidates, use_race_bound=False)
            assert base is not None
            item = {"upper_wall": upper_wall, "base": base}
            certificate.append(item)
            by_entry[upper_wall] = item
        else:
            item = by_entry[upper_wall]
        late_breaks = late_first_walls(a, b, initial, upper_wall, item["base"], stats)
        if make_certificate:
            item["repairs"] = generate_repairs(a, floor, late_breaks, solve)
        seen = set()
        for repair in item["repairs"]:
            mask, square, w = repair["key"]
            key = mask, square, tuple(w)
            assert key in late_breaks and key not in seen
            seen.add(key)
            layout, _ = late_breaks[key]
            spent = mask.bit_count()
            proof = repair["proof"]
            _, _, nodes = CHECK["replay_plan"](
                a, cell(square), layout, tuple(map(tuple, repair["candidates"])), proof,
                floor=floor, limit=15, stock=8-spent,
            )
            stats["repair_sprint_nodes"] += nodes
            stats["later_augmentation_breaks"] += 1
            stats["latest_finish_for_later_repairs"] = max(
                stats["latest_finish_for_later_repairs"],
                19 + 2 * (spent + proof["max_total_A_turns"]),
            )
        assert seen == late_breaks.keys()
    assert by_entry.keys() == set(slow_entries)
    if make_certificate:
        path.write_text(json.dumps(certificate, separators=(",", ":")), encoding="utf-8")
    return {"slow_entries": len(by_entry), "base_finish": 43, **stats}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--generate", action="store_true")
    options = parser.parse_args()
    print(json.dumps(run(options.generate), indent=2))
