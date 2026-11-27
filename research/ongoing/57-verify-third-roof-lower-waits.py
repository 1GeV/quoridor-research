"""Check the specified four-wall preparation with B pawn moves or waits."""
import json
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
ROOF = run_path(str(HERE / "56-verify-third-roof-wall-race.py"))
RULES = ROOF["RULES"]
cell, wall_legal, deleted, goal_distance, move_prefix, describe = (
    ROOF[name] for name in ("cell", "can_place", "deleted", "goal_distance", "move_prefix", "describe")
)
distances, compatible, neighbors, edge = (
    RULES[name] for name in ("distances", "compatible", "NEIGHBORS", "edge")
)

left = ("H", 2, 2)
middle = ("H", 6, 2)
right = ("H", 8, 2)
vertical = ("V", 1, 3)
weights = {left: 1, middle: 2, right: 4, vertical: 8}
table = {
    (0, "d3"): left,
    **{(1, name): middle for name in ("c3", "d3", "d4", "e3")},
    **{(3, name): right for name in ("c3", "d3", "e3", "f3")},
    **{(3, name): vertical for name in ("b3", "c4")},
    **{(7, name): vertical for name in ("b3", "c3", "c4", "d3")},
}


def verify_table(a, start_b, initial, weights, table, *, connected=True):
    full_layout = list(initial)
    for wall in weights:
        assert compatible(wall, full_layout)
        full_layout.append(wall)
    if connected:
        assert len(distances(a, deleted(full_layout))) == 81
    stack = [(0, start_b)]
    visited = set()
    preparation = set()
    terminal_distances = {}
    replies = 0
    while stack:
        mask, b = stack.pop()
        if (mask, b) in visited:
            continue
        visited.add((mask, b))
        layout = [*initial, *(wall for wall, weight in weights.items() if weight & mask)]
        distance = goal_distance(b, 1, deleted(layout))
        if distance >= 6:
            terminal_distances[(mask, b)] = distance
            continue
        key = mask, describe(b)
        wall = table[key]
        preparation.add(key)
        assert not mask & weights[wall]
        assert wall_legal(wall, layout, [a, b])
        layout.append(wall)
        closed = deleted(layout)
        assert a[1] - b[1] >= 2
        destinations = [b, *(p for p in neighbors[b] if edge(b, p) not in closed)]
        for destination in destinations:
            assert destination[1] > 1
            stack.append((mask | weights[wall], destination))
            replies += 1
    assert preparation == set(table)
    return {
        "augmented_connected_required": connected,
        "table_entries": len(preparation),
        "replies_checked": replies,
        "sprint_entries": len(terminal_distances),
        "lowest_sprint_entry_distance": min(terminal_distances.values()),
        "longest_preparation": max(mask.bit_count() for mask, _ in terminal_distances),
    }


def verify():
    (a, start_b), initial, stocks = move_prefix(ROOF["prefix"])
    assert stocks == [9, 7]
    result = verify_table(a, start_b, initial, weights, table)
    obstruction = ("V", 6, 2)
    current = [*initial, left]
    assert wall_legal(obstruction, current, [a, start_b])
    assert not compatible(middle, [*current, obstruction])
    result["V_f_2_is_legal_and_blocks_H_f_2"] = True
    return result


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2))

