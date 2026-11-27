"""Find abstract escape traces for strengthening the standard-opening delay."""
from functools import lru_cache
from itertools import combinations
from pathlib import Path
from runpy import run_path
import argparse
import json
import sys

HERE = Path(__file__).resolve().parent
RULES = run_path(str(HERE / "research-root-astra-rank-delay.py"))
CUTS, GRAPH, COMPONENT, COMPATIBLE = (RULES[name] for name in
                                     ("cuts", "graph", "component", "compatible"))
SLOTS = sorted(RULES["SLOTS"])


@lru_cache(maxsize=None)
def stop_mask(local):
    # Convert every strip to ranks 4 and 5.
    if any(wall[0] == "H" for wall in local):
        return 0
    blocked_files = 0
    for candidate in (("H", file, 4) for file in range(8)):
        if not COMPATIBLE(candidate, local):
            continue
        board = GRAPH((4, 5), (*local, candidate))
        if all(y in COMPONENT(board, x) for x, y in CUTS(candidate)):
            blocked_files |= 3 << candidate[1]
    return blocked_files


def strip_info(attacks):
    return [tuple((orientation, x, y + 4 - j) for orientation, x, y in attacks
                  if (y == j if orientation == "H" else abs(y - j) <= 1))
            for j in range(2, 8)]


def allowed_trace(masks, lateral_budget):
    # The lower bound optimistically starts in e2. Actually getting to any
    # other file on rank 2 costs at least its displacement from file e.
    frontier = {x: (abs(x - 4), (x,)) for x in range(9)
                if abs(x - 4) <= lateral_budget}
    for mask in masks:
        advanced = {}
        for x, (cost, trace) in frontier.items():
            for final in range(max(0, x - (lateral_budget - cost)),
                               min(8, x + (lateral_budget - cost)) + 1):
                if final == x and mask & (1 << x):
                    continue
                new_cost = cost + abs(x - final)
                if final not in advanced or new_cost < advanced[final][0]:
                    advanced[final] = new_cost, (*trace, final)
        frontier = advanced
        if not frontier:
            return None
    success = [(cost + (x == 4), trace) for x, (cost, trace) in frontier.items()
               if cost + (x == 4) <= lateral_budget]
    return min(success, default=None)


def main():
    assert not sys.flags.optimize
    parser = argparse.ArgumentParser()
    parser.add_argument("stock", type=int, choices=range(1, 5))
    parser.add_argument("--samples", type=int, default=10)
    parser.add_argument("--stop-first", action="store_true")
    args = parser.parse_args()
    tested = 0
    witnesses = 0
    examples = []
    spare = 5 - args.stock
    # Attacker walls farther outside these strips can only spend moves.
    material = [wall for wall in SLOTS if (2 <= wall[2] <= 7 if wall[0] == "H"
                                         else 1 <= wall[2] <= 8)]
    forbidden = {(a, b) for a in material for b in material if not COMPATIBLE(a, (b,))}
    for attacks in combinations(material, args.stock):
        if any((a, b) in forbidden for a, b in combinations(attacks, 2)):
            continue
        tested += 1
        local = strip_info(attacks)
        if sum(not entry for entry in local) > spare:
            continue
        masks = list(map(stop_mask, local))
        # Files this far away cannot occur before any forced crossing.
        reachable = sum(1 << x for x in range(9) if abs(x - 4) <= spare)
        if sum(mask & reachable == reachable for mask in masks) > spare:
            continue
        trace = allowed_trace(masks, spare)
        if trace:
            witnesses += 1
            if len(examples) < args.samples:
                examples.append({"walls": [f"{o}{chr(x + 97)}{y}" for o, x, y in attacks],
                                 "stop_masks": masks, "abstract_trace": trace})
            if args.stop_first:
                break
    result = {"defense_turns": 13, "attacker_walls": args.stock,
              "compatible_wall_sets_checked": tested, "relaxed_witnesses": witnesses,
              "examples": examples}
    dest = HERE / f"research-root-delay-13-k{args.stock}.json"
    if not args.stop_first:
        dest.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({**result, "examples": examples[:4]}, indent=2))


if __name__ == "__main__":
    main()
