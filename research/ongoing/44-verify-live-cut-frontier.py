"""Check the Stage 43 correction geometry and both sharp Stage 44 histories."""

import json
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
RULES = run_path(str(HERE / "12-verify-protected-path.py"))
SLOTS, EDGES, compatible, can_place, deleted, edge, cell, movable = (
    RULES[name] for name in (
        "SLOTS", "EDGES", "compatible", "can_place", "deleted", "edge", "cell", "movable"
    )
)
CORRECTION_CELLS = [cell("e4"), cell("e6")]
CORRECTION_SLOTS = [("H", 4, 7), ("H", 4, 8)]


def center_route(b_row):
    return {edge((5, row), (5, row + 1)) for row in range(1, b_row)}


def choose_correction(walls):
    return next(slot for slot in CORRECTION_SLOTS if compatible(slot, walls))


def verify_correction():
    choices = {7: 0, 8: 0}
    for first in SLOTS:
        if EDGES[first] & center_route(9):
            continue
        assert can_place(first, [], CORRECTION_CELLS)
        reply = choose_correction([first])
        assert can_place(reply, [first], CORRECTION_CELLS)
        assert not EDGES[reply] & center_route(6)
        assert EDGES[reply] & center_route(9)
        choices[reply[2]] += 1
    assert sum(choices.values()) == 112
    return choices


def verify_frontier(rounds, cut):
    pawns = [cell("e1"), cell("e9")]
    walls = []
    stock = [10, 10]
    for number, (a_move, b_reply) in enumerate(rounds, start=1):
        if isinstance(a_move, tuple):
            assert stock[0] > 0 and can_place(a_move, walls, pawns)
            assert not EDGES[a_move] & center_route(pawns[1][1])
            walls.append(a_move)
            stock[0] -= 1
        else:
            a_cell = cell(a_move)
            assert a_cell in set(movable(*pawns, deleted(walls)))
            assert a_cell[1] != 9
            pawns[0] = a_cell
        correction = (
            number == 4 and pawns == CORRECTION_CELLS
            and stock[0] == 9 and not deleted(walls) & center_route(9)
        )
        if correction:
            assert b_reply == choose_correction(walls)
            assert stock[1] > 0 and can_place(b_reply, walls, pawns)
            walls.append(b_reply)
            stock[1] -= 1
            continue
        b_cell = cell(b_reply)
        x, y = pawns[1]
        expected = (x, y - 2) if pawns[0] == (x, y - 1) else (x, y - 1)
        assert b_cell == expected and b_cell[1] != 1
        assert b_cell in set(movable(pawns[1], pawns[0], deleted(walls)))
        pawns[1] = b_cell
    assert stock[0] > 0 and can_place(cut, walls, pawns)
    assert EDGES[cut] & center_route(pawns[1][1])
    stock[0] -= 1
    return {"cut_half_turn": 2 * len(rounds) + 1, "pawns": pawns, "remaining_walls": stock}


if __name__ == "__main__":
    no_correction = [(("H", 1, row), f"e{9-row}") for row in range(1, 8)]
    with_correction = [
        (("H", 1, 8), "e8"), ("e2", "e7"), ("e3", "e6"), ("e4", ("H", 4, 7)),
        (("H", 1, 7), "e5"), ("d4", "e4"), (("H", 1, 6), "e3"), (("H", 1, 5), "e2"),
    ]
    cut = ("H", 4, 1)
    first = verify_frontier(no_correction, cut)
    second = verify_frontier(with_correction, cut)
    assert (first["cut_half_turn"], first["remaining_walls"]) == (15, [2, 10])
    assert (second["cut_half_turn"], second["remaining_walls"]) == (17, [5, 9])
    print(json.dumps({
        "correction_geometry_by_gap": verify_correction(),
        "no_correction": first, "after_correction": second,
    }, indent=2))

