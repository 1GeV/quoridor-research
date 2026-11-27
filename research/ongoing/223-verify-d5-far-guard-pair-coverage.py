"""Count the three-spend arrivals covered by the far guard-pair theorem."""
from collections import Counter, defaultdict
from itertools import combinations
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
MODEL = run_path(str(HERE / "200-verify-ve3-pawn-first-one-spend.py"))
BITS = run_path(str(HERE / "slice-bit-route-components.py"))
GRAPH = MODEL["MODEL"]
RULES, REPLAY, CELL, NAME, load = (MODEL[key] for key in ("RULES", "REPLAY", "CELL", "NAME", "load"))
OUT = HERE / "223-d5-far-guard-pair-coverage-check.json"
GUARDS = ("Ha7", "Hb8")


def verify():
    proof = load("222-d5-far-two-guard-completion-check.json")
    history = proof["history"]
    reference = REPLAY(history + ["g5", "Vd3"])[4]
    start = CELL("c5")
    defender_labels = proof["defender_layers"][0]
    assert proof["complete_deadline"] == 81 and defender_labels == ["g8", "h7", "i6"]
    walls = {o + NAME((x, y)): (o, x, y) for (o, x, y), _ in RULES["wall_layouts"](reference)}
    wall_edges = {label: RULES["rules"]["EDGES"][slot] for label, slot in walls.items()}
    components = BITS["make_components"](RULES["closed"](reference), wall_edges)
    square_bit = lambda q: 1 << BITS["square_index"](q)
    a_mask = square_bit(start)
    b_masks = {label: square_bit(CELL(label)) for label in defender_labels}
    names = sorted(walls)
    compatible_neighbors = {w: {q for q in names if q != w and
                                RULES["compatible"](walls[q], (walls[w],))}
                            for w in names}
    conflict = {w: {g for g in GUARDS if w != g and g not in compatible_neighbors[w]} for w in names}
    assert all(g in walls for g in GUARDS) and GUARDS[1] in compatible_neighbors[GUARDS[0]]
    stats, incompatibles, obstructions = Counter(), Counter(), defaultdict(set)
    checked = 0

    def paired_anchors(anchors):
        return tuple(sorted(set(anchors) | set(GUARDS)))

    def blocked(anchors, b_mask):
        up, down = components(paired_anchors(anchors))
        return (not up & a_mask, not down & b_mask)

    for first in names:
        for second in sorted(q for q in compatible_neighbors[first] if q > first):
            for third in sorted(q for q in compatible_neighbors[first] & compatible_neighbors[second]
                                if q > second):
                triple = first, second, third
                upper, lower = components(triple)
                if not upper & a_mask:
                    continue
                active = {label: mask for label, mask in b_masks.items() if lower & mask}
                if not active:
                    continue
                stats["compatible_legal_layouts"] += 1
                stats["legal_positions"] += len(active)
                if stats["compatible_legal_layouts"] % 257 == 0:
                    board = reference
                    for wall in triple:
                        board = GRAPH["add_wall"](board, wall)
                    for goal, mask in ((9, upper), (1, lower)):
                        assert mask == sum(map(square_bit, RULES["goal_component"](board, goal)))
                        checked += 1
                failures = [wall for wall in triple if conflict[wall]]
                if failures:
                    incompatibles["/".join(failures)] += len(active)
                    stats["geometry_blocked"] += len(active)
                    continue
                good = 0
                for label, mask in active.items():
                    if not any(blocked(triple, mask)):
                        good += 1
                        continue
                    stats["route_blocked"] += 1
                    for size in range(4):
                        minima = [subset for subset in combinations(triple, size)
                                  if any(blocked(subset, mask))]
                        if minima:
                            for subset in minima:
                                obstructions[label].add("/".join(subset))
                            break
                    else:
                        raise AssertionError(triple)
                stats["covered"] += good
                if good == len(active):
                    stats["complete_layouts"] += 1
    assert stats["legal_positions"] == stats["geometry_blocked"] + stats["route_blocked"] + stats["covered"]
    individual = {k: sorted(v) for k, v in conflict.items() if v}
    return {"history": history, "counts": dict(stats), "coordinate_cross_checks": checked,
            "guard_incompatibilities": individual,
            "geometric_obstruction_groups": dict(sorted(incompatibles.items())),
            "minimum_route_obstructions_by_square": {k: sorted(v) for k, v in sorted(obstructions.items())}}


def main():
    assert sys.flags.optimize == 0
    result = verify()
    if sys.argv[1:] == ["--record"]:
        OUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert not sys.argv[1:] and load(OUT.name) == result
    print(result["counts"], "coordinate cross-checks", result["coordinate_cross_checks"])
    print("Geometric blockers", result["guard_incompatibilities"])
    print("Route blockers", result["minimum_route_obstructions_by_square"])


if __name__ == "__main__":
    main()
