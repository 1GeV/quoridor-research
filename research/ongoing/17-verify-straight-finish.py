"""Verify the explicit examples of a protected run with contact."""
from pathlib import Path
from runpy import run_path
import json

board = run_path(str(Path(__file__).with_name("12-verify-protected-path.py")))
cell, move_prefix, movable, deleted, edge, EDGES, SLOTS, can_place, compatible = (
    board[n] for n in ("cell", "move_prefix", "movable", "deleted", "edge", "EDGES",
                       "SLOTS", "can_place", "compatible")
)
support = [(("H", 3, r), ("H", 6, r)) for r in (1, 2, 3)]
waiting = [("d1", "e8"), ("e1", "e7"), ("d1", "e6"), ("e1", "e5")]
finish_path = tuple(map(cell, ("e4", "e3", "e2", "e1")))
path_edges = {edge(a, b) for a, b in zip(finish_path, finish_path[1:])}


def case(sealed):
    extra = [(("V", 4, 1), ("V", 5, 1))] if sealed else []
    sequence = support + waiting + extra + [("e2", "e4")]
    pawns, walls, inventory = move_prefix(sequence)
    closed = deleted(walls)
    assert cell("e3") in set(movable(*pawns, closed))
    pawns[0] = cell("e3")
    assert pawns[1] == cell("e4") and not (path_edges & closed)
    assert all(not compatible(w, walls) for w in SLOTS if path_edges & EDGES[w])
    assert cell("e2") in set(movable(pawns[1], pawns[0], closed))
    pawns[1] = cell("e2")
    count = 0
    if not sealed:
        actions = [(dest, closed) for dest in movable(*pawns, closed)]
        actions.extend((pawns[0], deleted((*walls, w))) for w in SLOTS if can_place(w, walls, pawns))
        for a, graph in actions:
            assert a[1] != 9 and any(b[1] == 1 for b in movable(pawns[1], a, graph))
            count += 1
    else:
        assert cell("e1") in set(movable(*pawns, closed))
        pawns[0] = cell("e1")
        for b, next_move, response in (("e2", "e3", "e3"), ("e3", "e2", "e2")):
            location = cell(b)
            assert cell(next_move) in set(movable(location, pawns[0], closed))
            closed_cases = [closed]
            closed_cases.extend(deleted((*walls, w)) for w in SLOTS
                                if can_place(w, walls, [pawns[0], location]))
            for graph in closed_cases:
                assert set(movable(pawns[0], location, graph)) == {cell(response)}
                assert cell("e1") in set(movable(location, cell(response), graph))
                assert cell(next_move) in set(movable(location, pawns[0], graph))
                count += 1
    return {"walls": len(walls), "reserves": inventory, "prefix_half_turns": 2 * len(sequence) + 1,
            "initial_reply": "e4 jumps to e2", "checked_followups": count}


if __name__ == "__main__":
    print(json.dumps({"diagonal_finish": case(False), "endpoint_retreat": case(True)}, indent=2))
