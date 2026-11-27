"""Verify the west-approach policy and isolate the one uncovered reply."""
from pathlib import Path
from runpy import run_path
import json

HERE = Path(__file__).resolve().parent
S = run_path(str(HERE / "75-verify-funneling-wall.py"))
R, BASE, h, name, cell = (S[k] for k in ("R", "BASE", "h", "name", "cell"))
placements, wall_edges = R["SLOTS"], R["EDGES"]
edge, moves, legal, deleted = (R[k] for k in ("edge", "movable", "can_place", "deleted"))
dist, goal = R["distances"], R["goal_distance"]
a, c8, c9 = map(cell, ("c7", "c8", "c9"))
ride = list(map(cell, ("c8", "b8", "a8", "a9")))
funnel, suppress, block_entry = h("a", 7), h("b", 8), h("c", 7)


def won_after(layout, b):
    """A has the first move. Return the certified worst number of A turns."""
    closed = deleted(layout)
    assert edge(a, c8) not in closed
    assert b[1] <= 5 and goal(b, 1, closed) >= 4
    if suppress in layout:
        # Three actual B replies. All A actions end on rows 8 or 9.
        assert b[1] <= 4
        assert edge(c8, c9) in closed
        verify_suffix(closed, expect_open=True)
        return 4

    assert edge(c8, c9) not in closed
    # B can cut the immediate finish only through H(b,8).
    assert all(w == suppress for w in placements if edge(c8, c9) in wall_edges[w]
               and R["compatible"](w, layout))
    if not legal(suppress, layout, (c8, b)):
        # Legality is tested at B's reply, after A has moved.
        return 2
    # The cut spends one reply. B can now make at most two pawn moves,
    # starting in row at most 5. No jump or target occupancy is possible.
    verify_suffix(deleted((*layout, suppress)), expect_open=True)
    return 4


def verify_suffix(closed, expect_open):
    for p, q in zip(ride, ride[1:]):
        e = edge(p, q)
        if expect_open:
            assert e not in closed
        assert all(z[1] != 9 for z in dist(p, closed | {e}))


def prefix():
    p = list(BASE["prefix"])
    p[7] = ("d7", p[7][1])
    p[8] = ("c7", p[8][1])
    return p


def deferred_repair(layout, b, stock):
    """A first steps to c8. Any attack then forces a single exact reply."""
    closed = deleted(layout)
    assert b[1] <= 4
    assert c8 in set(moves(a, b, closed))
    assert edge(c8, c9) not in closed
    assert all(w == suppress for w in placements if edge(c8, c9) in wall_edges[w]
               and R["compatible"](w, layout))
    clock = goal(b, 1, closed)
    assert clock is not None and clock >= 2
    if stock[1] == 0 or not legal(suppress, layout, (c8, b)):
        return 2
    assert clock >= 4 and stock[0] >= 1
    attacked = (*layout, suppress)
    assert legal(funnel, attacked, (c8, b))
    verify_suffix(deleted((*attacked, funnel)), expect_open=True)
    # The first reply was spent on the attack. Only three B replies remain
    # after the repair. Before each, B is in row 6 or below.
    assert b[1] + 2 <= 6 and b[1] + 3 < 8
    return 5


def verify_lower_first():
    (start, b), layout, stock = R["move_prefix"](prefix())
    assert start == a
    lower = h("b", 2)
    assert legal(lower, layout, (a, b))
    root = (*layout, lower)
    after_a_stock = [stock[0] - 1, stock[1]]
    pawn_replies = {name(q): q for q in moves(b, a, deleted(root))}
    wall_replies = [w for w in placements if legal(w, root, (a, b))]
    assert set(pawn_replies) == {"c3", "d4", "e3"} and len(wall_replies) == 112
    omitted = {h("b", 7), h("b", 8), h("c", 7),
               ("V", 1, 7), ("V", 1, 8), ("V", 2, 7)}
    wall_wins = {}
    for w in wall_replies:
        if w in omitted:
            continue
        actual = (*root, w)
        if w == funnel:
            bound = won_after(actual, b)
        else:
            bound = deferred_repair(actual, b, [after_a_stock[0], after_a_stock[1] - 1])
        wall_wins[repr(w)] = bound
    assert omitted <= set(wall_replies)
    pawn_wins = {label: deferred_repair(root, pawn_replies[label], after_a_stock)
                 for label in ("c3", "d4")}
    return {"available_wall_replies": len(wall_replies),
            "available_pawn_replies": sorted(pawn_replies),
            "wall_wins": wall_wins, "pawn_wins": pawn_wins,
            "omitted_walls": sorted(omitted), "omitted_pawns": ["e3"],
            "win_by": 29}


def fixed_defender_race(closed, b):
    route = list(map(cell, ("d4", "e4", "f4", "f3", "f2", "f1")))
    assert route[0] == b and route[-1][1] == 1
    positions = {a}
    counts = []
    for current, following in zip(route, route[1:]):
        positions = {q for p in positions for q in moves(p, current, closed)}
        assert positions
        assert all(q[1] != 9 and following in set(moves(current, q, closed))
                   for q in positions)
        counts.append(len(positions))
    return {"B_route": list(map(name, route)), "A_positions_by_turn": counts}


def audit():
    fast_cases = {}
    for b_reply in ("d4", "e3"):
        p = [*prefix(), (funnel, b_reply)]
        (x, b), layout, stock = R["move_prefix"](p)
        assert x == a
        closed = deleted(layout)
        assert b[1] <= 4 and goal(b, 1, closed) >= 3
        # In the four-action line the first B reply is spent on the cut.
        assert edge(a, c8) not in closed and edge(c8, c9) not in closed
        assert all(w == suppress for w in placements if edge(c8, c9) in wall_edges[w]
                   and R["compatible"](w, layout))
        assert legal(suppress, layout, (c8, b))
        verify_suffix(deleted((*layout, suppress)), expect_open=True)
        fast_cases[b_reply] = {"half_turn": 20, "stocks": stock,
                               "B_distance": goal(b, 1, closed), "win_by": 27}

    base = [*prefix(), (h("b", 2), "d4")]
    (x, b), layout, stock = R["move_prefix"](base)
    assert x == a and legal(funnel, layout, (a, b))
    assert stock == [8, 7]
    layout = (*layout, funnel)
    pawn_replies = sorted(set(moves(b, a, deleted(layout))))
    pawn = {name(q): won_after(layout, q) for q in pawn_replies}
    assert set(pawn) == {"c4", "d3", "d5", "e4"}
    replies = [w for w in placements if legal(w, layout, (a, b))]
    exceptions = []
    walls = {}
    for w in replies:
        actual = (*layout, w)
        if edge(a, c8) in deleted(actual):
            exceptions.append(w)
            continue
        walls[repr(w)] = won_after(actual, b)
    assert exceptions == [block_entry] and len(replies) == 109

    # Exact counterplay against pawn-only A in the exceptional branch.
    blocked = deleted((*layout, block_entry))
    route_a = goal(a, 9, blocked)
    clock_b = goal(b, 1, blocked)
    assert (route_a, clock_b) == (6, 5)
    return {"half_turn_20": fast_cases, "lower_first": verify_lower_first(),
            "first_wall_on_21": funnel,
            "legal_replies_on_22": len(replies) + len(pawn_replies),
            "winning_wall_replies": walls, "winning_pawn_replies": pawn,
            "undischarged_reply": block_entry,
            "ordinary_distances_in_exception": [route_a, clock_b],
            "counterplay": fixed_defender_race(blocked, b)}


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))

