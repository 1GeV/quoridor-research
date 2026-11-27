"""Verify the fixed preparation and all pawn replies after a third roof wall."""
import json
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
RULES = run_path(str(HERE / "12-verify-protected-path.py"))
can_place, cell, deleted, goal_distance, movable, move_prefix = (
    RULES[name] for name in (
        "can_place", "cell", "deleted", "goal_distance", "movable", "move_prefix"
    )
)
a_wall = ("H", 4, 2)
north_walls = [("H", 4, 8), ("H", 6, 8), ("H", 8, 8)]
prefix = [
    ("e2", "e8"), ("e3", "e7"), ("e4", "e6"), ("e5", "e4"), ("e6", "e3"),
    (a_wall, "d3"), ("e7", north_walls[0]), ("f7", north_walls[1]), ("g7", north_walls[2]),
]
table = {
    (): ("H", 2, 2),
    ("c3",): ("V", 1, 3),
    ("d4",): ("H", 6, 2),
    ("e3",): ("H", 6, 2),
    ("c3", "d3"): ("H", 6, 2),
    ("d4", "c4"): ("V", 1, 3),
    ("d4", "d3"): ("V", 1, 3),
    ("e3", "d3"): ("V", 1, 3),
    ("e3", "f3"): ("H", 8, 2),
    ("c3", "d3", "e3"): ("H", 8, 2),
    ("d4", "d3", "e3"): ("H", 8, 2),
    ("e3", "d3", "e3"): ("H", 8, 2),
}


def describe(pawn):
    return chr(pawn[0] + 96) + str(pawn[1])


def verify_preparation():
    (a, b), walls, stocks = move_prefix(prefix)
    assert (a, b, stocks) == (cell("g7"), cell("d3"), [9, 7])
    assert walls == [a_wall, *north_walls]
    stack = [(b, tuple(walls), ())]
    terminal = []
    visited = set()
    while stack:
        b, walls, history = stack.pop()
        distance = goal_distance(b, 1, deleted(walls))
        if distance >= 6:
            terminal.append({"B_destinations": history, "distance": distance})
            continue
        wall = table[history]
        visited.add(history)
        assert len(history) < 4 and a[1] - b[1] >= 2
        assert can_place(wall, walls, [a, b])
        next_walls = (*walls, wall)
        assert all(p[1] < 7 and q[1] < 7 for p, q in RULES["EDGES"][wall])
        for destination in set(movable(b, a, deleted(next_walls))):
            assert destination[1] != 1
            stack.append((destination, next_walls, (*history, describe(destination))))
    assert visited == set(table)
    return {
        "preparation_decisions": len(visited),
        "preparation_terminal_count": len(terminal),
        "max_preparation_moves": max(len(record["B_destinations"]) for record in terminal),
        "min_terminal_distance": min(record["distance"] for record in terminal),
        "terminal_histories": terminal,
    }


def verify_sprint_geometry():
    closed = deleted((a_wall, *north_walls))
    visited = 0
    pawn_cells = [(file, row) for file in range(1, 10) for row in range(1, 10)]
    starts = [cell("g7")] + [(file, 8) for file in range(1, 8)]
    for a in starts:
        for b in pawn_cells:
            if a == b:
                continue
            path = set(movable(a, b, closed))
            if a == cell("g7"):
                intended = cell("f8") if b == cell("g8") else cell("g8")
                assert intended in path
            elif a[0] <= 3:
                assert any(destination[1] == 9 for destination in path)
            else:
                step = (a[0] - 1, 8)
                intended = (a[0] - 2, 8) if b == step else step
                assert intended in path
            visited += 1
    return visited


if __name__ == "__main__":
    result = verify_preparation()
    result["sprint_pawn_configurations_checked"] = verify_sprint_geometry()
    print(json.dumps(result, indent=2))

