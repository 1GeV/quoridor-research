"""Construct and verify finite preparation tables after B's first lower wall."""

from collections import Counter
from functools import cache
import json
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PROOF = run_path(str(HERE / "57-verify-third-roof-lower-waits.py"))
ROOF = PROOF["ROOF"]
RULES = PROOF["RULES"]
cell, describe = PROOF["cell"], PROOF["describe"]
compatible, connected_distances = PROOF["compatible"], PROOF["distances"]
deleted, goal_distance = PROOF["deleted"], PROOF["goal_distance"]
edge, neighbors = PROOF["edge"], PROOF["neighbors"]
wall_legal, verify_table = PROOF["wall_legal"], PROOF["verify_table"]
start_wall = PROOF["left"]
center, east_end, west_gate = PROOF["middle"], PROOF["right"], PROOF["vertical"]
east_floor, center_floor, west_floor, far_floor = (
    ("H", 6, 1), ("H", 4, 1), ("H", 2, 1), ("H", 8, 1)
)
floor_plan = (east_floor, center_floor, west_floor, west_gate, far_floor)
replacement = {
    ("H", 1, 4): (*floor_plan, center),
    center: (east_end, west_gate),
    east_end: (center, west_gate),
    ("V", 1, 2): (center, east_end),
    west_gate: (center, east_end),
    ("V", 1, 4): (center, east_end, ("V", 1, 2)),
    ("V", 2, 1): (center, west_gate, east_floor, center_floor, far_floor),
    ("V", 4, 1): (center, west_gate, east_floor, west_floor, far_floor),
    ("V", 6, 2): floor_plan,
    ("V", 8, 2): (center, west_gate, ("H", 7, 1)),
}


def connected_augmentation(a, walls, candidates):
    layout = list(walls)
    for candidate in candidates:
        if not compatible(candidate, layout):
            return False
        layout.append(candidate)
    return len(connected_distances(a, deleted(layout))) == 81


def construct_table(a, initial_b, initial, candidates, *, connected=True):
    if connected:
        assert connected_augmentation(a, initial, candidates)
    weights = {wall: 1 << index for index, wall in enumerate(candidates)}

    @cache
    def closed_edges(mask):
        layout = (*initial, *(wall for wall in candidates if weights[wall] & mask))
        return deleted(layout)

    @cache
    def replies(b, mask):
        return {b, *(p for p in neighbors[b] if edge(b, p) not in closed_edges(mask))}

    @cache
    def decision(b, mask):
        if goal_distance(b, 1, closed_edges(mask)) >= 6:
            return "sprint"
        if a[1] - b[1] < 2:
            return None
        for wall in candidates:
            if weights[wall] & mask:
                continue
            next_mask = mask | weights[wall]
            if all(p[1] > 1 and decision(p, next_mask) is not None for p in replies(b, next_mask)):
                return wall
        return None

    table = {}
    stack = [(0, initial_b)]
    seen = set()
    while stack:
        mask, b = stack.pop()
        if (mask, b) in seen:
            continue
        seen.add((mask, b))
        action = decision(b, mask)
        assert action is not None
        if action == "sprint":
            continue
        table[mask, describe(b)] = action
        next_mask = mask | weights[action]
        stack.extend((next_mask, p) for p in replies(b, next_mask))
    audit = verify_table(a, initial_b, initial, weights, table, connected=connected)
    return {
        "candidates": candidates,
        "table": [
            {"mask": mask, "B": named_b, "wall": wall}
            for (mask, named_b), wall in sorted(table.items())
        ],
        "audit": audit,
    }


def run():
    (a, b), initial, _ = PROOF["move_prefix"](ROOF["prefix"])
    assert wall_legal(start_wall, initial, [a, b])
    after_start = [*initial, start_wall]
    counts = Counter()
    tables = []
    unresolved = []
    for wall in RULES["SLOTS"]:
        if not wall_legal(wall, after_start, [a, b]):
            continue
        if any(min(p[1], q[1]) >= 7 for p, q in RULES["EDGES"][wall]):
            counts["upper"] += 1
            continue
        layout = [*after_start, wall]
        if connected_augmentation(a, layout, (center, east_end, west_gate)):
            counts["original_table"] += 1
        elif wall in replacement:
            tables.append({"B_wall": wall, **construct_table(a, b, layout, replacement[wall])})
            counts["replacement_table"] += 1
        else:
            counts["unresolved_lower"] += 1
            unresolved.append(wall)
    assert counts == {"upper": 31, "original_table": 63, "replacement_table": 10, "unresolved_lower": 8}
    return {
        "counts": counts,
        "unresolved_lower": unresolved,
        "maximum_replacement_preparation": max(t["audit"]["longest_preparation"] for t in tables),
        "replacement_tables": tables,
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))

