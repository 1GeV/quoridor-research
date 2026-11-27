"""Check a losing contact exit under full noncentral reflection."""
from pathlib import Path
from runpy import run_path
import json

board = run_path(str(Path(__file__).with_name("12-verify-protected-path.py")))
cell, move_prefix, movable, deleted, goal_distance = (
    board[n] for n in ("cell", "move_prefix", "movable", "deleted", "goal_distance")
)
entry = [("d1", "d9"), ("d2", "d8"), ("d3", "d7"), ("d4", "d6"), ("e4", "e6")]
wall_actions = ["Vd3", "Ve3", "He2", "Ha1", "He1", "Hh1", "Ha2", "Hh2", "Ha4", "Hh4"]
target = ["d5", "d6", "d7", "d8", "d9"]


def reflect(p):
    return p[0], 10 - p[1]


def verify():
    paired = []
    for label in wall_actions:
        kind, x, y = label[0], ord(label[1]) - ord("a") + 1, int(label[2])
        assert kind == "H" or y not in (4, 5)
        paired.append(((kind, x, y), (kind, x, 9 - y)))

    pivot = entry + paired + [("e5", "e4")]
    pawns, walls, reserves = move_prefix(pivot)
    assert pawns == [cell("e5"), cell("e4")] and reserves == [0, 0]
    for a, b in entry:
        assert reflect(cell(a)) == cell(b) and cell(a)[1] < 5
    graph = deleted(walls)
    assert cell("e5") in set(movable(cell("e4"), cell("e6"), graph))
    # At contact B used the straight jump (e6, e5, e4).
    assert cell("e4") in set(movable(cell("e6"), cell("e5"), graph))
    assert goal_distance(pawns[0], 9, graph) == 5
    assert goal_distance(pawns[1], 1, graph) == 6

    def check_route(start_b):
        found = {(cell("e5"), start_b)}
        reply_edges = []
        for name in target:
            dst = cell(name)
            next_positions = set()
            replies = 0
            for a, b in found:
                assert dst in set(movable(a, b, graph))
                if dst[1] == 9:
                    continue
                for response in set(movable(b, dst, graph)):
                    assert response[1] != 1
                    next_positions.add((dst, response))
                    replies += 1
            reply_edges.append(replies)
            found = next_positions
        assert not found
        return reply_edges

    contact_replies = set(movable(cell("e6"), cell("e5"), graph))
    assert contact_replies == {cell("e4"), cell("e7")}
    reply_edges = {b: check_route(cell(b)) for b in ("e4", "e7")}
    return {"prefix_half_turns": 2 * len(pivot), "rounds": pivot,
            "pivot": ["e5", "e4", "A"], "reserves": reserves,
            "distance_A": 5, "distance_B": 6,
            "A_route": target, "B_edges_by_round": reply_edges,
            "A_win_by_half_turn_from_pivot": 2 * len(target) - 1}


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2))
