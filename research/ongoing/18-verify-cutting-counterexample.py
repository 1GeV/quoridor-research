"""Check the first-cut counterexample against a specific matching policy."""
from pathlib import Path
from runpy import run_path
import json

board = run_path(str(Path(__file__).with_name("12-verify-protected-path.py")))
cell, move_prefix, movable, deleted, edge, EDGES, SLOTS, can_place, compatible = (
    board[n] for n in ("cell", "move_prefix", "movable", "deleted", "edge", "EDGES",
                       "SLOTS", "can_place", "compatible")
)

a_walls = [("H", 3, 7), ("H", 6, 7), ("H", 3, 8), ("H", 6, 8), ("V", 4, 2), ("V", 5, 2)]
walls = []
opening = []
for placed in a_walls:
    assert can_place(placed, walls, [cell("e1"), cell("e9")])
    walls.append(placed)
    reply = next(w for w in SLOTS if w[0] == "V" and compatible(w, walls))
    assert can_place(reply, walls, [cell("e1"), cell("e9")])
    opening.append((placed, reply))
    walls.append(reply)

race = [("e2", "e8"), ("e3", "e7"), ("e4", "e6"),
        ("e5", "e4"), ("e6", "e3"), ("e7", "e2")]
pawns, walls, reserves = move_prefix(opening + race)
for i, (a, b) in enumerate(race):
    assert cell(b) == (5, 8 - i - int(i >= 3))
cut = ("H", 4, 1)
assert can_place(cut, walls, pawns)
walls.append(cut)
closed = deleted(walls)
assert set(movable(pawns[1], pawns[0], closed)) == {cell("e3")}
routes = [("e7", "e8"), ("e8", "e9")]
route_edges = {edge(*map(cell, pair)) for pair in routes}
assert not route_edges & closed
assert all(not compatible(w, walls) for w in SLOTS if route_edges & EDGES[w])

checked_first_replies = 0
checked_second_replies = 0
for b, accumulated in [(cell("e3"), tuple(walls))] + [
        (pawns[1], (*walls, w)) for w in SLOTS if can_place(w, walls, pawns)]:
    graph = deleted(accumulated)
    a = cell("e8")
    assert a in set(movable(pawns[0], b, graph))
    for second in movable(b, a, graph):
        assert second[1] != 1
        assert cell("e9") in set(movable(a, second, graph))
        checked_second_replies += 1
    if len(accumulated) == len(walls):
        rem = reserves[1]
    else:
        rem = reserves[1] - 1
    if rem > 0:
        for w in SLOTS:
            if can_place(w, accumulated, [a, b]):
                assert cell("e9") in set(movable(a, b, deleted((*accumulated, w))))
                checked_second_replies += 1
    checked_first_replies += 1
print(json.dumps({"placements": opening, "race": race, "first_cut": cut,
                  "cut_at_half_turn": 25, "checked_first_replies": checked_first_replies,
                  "checked_second_reply_edges": checked_second_replies,
                  "forced_A_finish_at_half_turn": 29}, indent=2))

