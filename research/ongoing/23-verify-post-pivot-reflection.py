"""Verify a failure of continuing wall reflection after midline contact."""
from pathlib import Path
from runpy import run_path
import json

board = run_path(str(Path(__file__).with_name("12-verify-protected-path.py")))
cell, move_prefix, movable, deleted, can_place, goal_distance = (
    board[n] for n in ("cell", "move_prefix", "movable", "deleted", "can_place", "goal_distance")
)

# The lower row gaps list nine horizontal placements by A.
opening_slots = [("a", 1), ("e", 1), ("h", 1), ("a", 2), ("e", 2), ("h", 2),
                 ("e", 3), ("a", 4), ("h", 4)]


def horizontal(column, row):
    return ("H", ord(column) - ord("a") + 1, row)


def reflected(w):
    kind, column, gap = w
    assert kind == "H"
    return kind, column, 9 - gap


def verify():
    a_walls = [horizontal(*slot) for slot in opening_slots]
    walls_first = [(w, reflected(w)) for w in a_walls]
    pawns, walls, inv = move_prefix(walls_first)
    board_edges = deleted(walls)
    # Reach e4/e6 from below/above without entering row 5.
    # The e-file lower gaps 1,2,3 are closed, so use d-file as far as row 4.
    entry = [("d1", "d9"), ("d2", "d8"), ("d3", "d7"), ("d4", "d6"),
             ("e4", "e6"), ("e5", "e4")]
    # The desired d-file crosses all lower gaps 1–3 in this layout.
    pawns, walls, inv = move_prefix(walls_first + entry)
    assert pawns == [cell("e5"), cell("e4")] and inv == [1, 1]
    pawns[0] = cell("e6")
    assert pawns[0] in set(movable(cell("e5"), pawns[1], board_edges))
    choices = set(movable(pawns[1], pawns[0], board_edges))
    data = {
        "d4": (horizontal("c", 3), ("f6", "g6", "g7", "g8", "g9")),
        "f4": (horizontal("g", 3), ("d6", "d7", "d8", "d9")),
        "e5": (horizontal("c", 3), ("f6", "g6", "g7", "g8", "g9")),
    }
    assert choices == {cell(name) for name in data}
    results = []
    for name, (wall, path) in data.items():
        positions = [pawns[0], cell(name)]
        reply = reflected(wall)
        assert can_place(wall, walls, positions)
        assert can_place(reply, [*walls, wall], positions)
        graph = deleted([*walls, wall, reply])
        states = {tuple(positions)}
        transitions = 0
        for square in path:
            a_goal = cell(square)
            after = set()
            for a, b in states:
                assert a_goal in set(movable(a, b, graph))
                if a_goal[1] == 9:
                    continue
                for b_goal in movable(b, a_goal, graph):
                    assert b_goal[1] != 1
                    transitions += 1
                    after.add((a_goal, b_goal))
            states = after
        assert not states
        results.append({"B_initial_pawn_response": name, "A_wall": wall, "reflected_reply": reply,
                        "A_path": path, "B_reply_edges_checked": transitions,
                        "B_static_distance_to_goal": goal_distance(positions[1], 1, graph)})
    return {"opening_wall_pairs": walls_first, "pawn_pivot_prefix": entry, "pivot": ["e5", "e4", "A"],
            "reserves_at_pivot": inv, "after_A_plays": "e6", "branches": results}


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2))

