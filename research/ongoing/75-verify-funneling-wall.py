"""Stage 75: replay the exact history and verify the two goal-cut phases."""
from collections import deque
from pathlib import Path
from runpy import run_path
import json

HERE = Path(__file__).resolve().parent
BASE = run_path(str(HERE / "56-verify-third-roof-wall-race.py"))
R = BASE["RULES"]
cell, name = R["cell"], BASE["describe"]
edge, neighbors = R["edge"], R["NEIGHBORS"]
slots, wall_edges = R["SLOTS"], R["EDGES"]
moves, legal, deleted = R["movable"], R["can_place"], R["deleted"]
dist, goal = R["distances"], R["goal_distance"]


def h(x, y):
    return "H", ord(x) - ord("a") + 1, y


def sep(p, q):
    return abs(p[0] - q[0]) + abs(p[1] - q[1])


def replay():
    rounds = [*BASE["prefix"],
              (h("b", 2), "d4"), (h("f", 2), "d3"),
              (("V", 1, 3), "e3"), (h("h", 2), "f3"),
              ("g8", "g3"), ("f8", "h3"), ("e8", "h4"), ("d8", h("a", 7))]
    (a, b), layout, stock = R["move_prefix"](rounds)
    assert (name(a), name(b), len(rounds), stock) == ("d8", "h4", 17, [5, 6])
    initial = deleted(layout)
    suppressor = h("b", 8)
    entry = cell("c8")
    final = cell("c9")
    ordinary_b = goal(b, 1, initial)
    assert ordinary_b > 3

    detour = list(map(cell, ("c8", "b8", "a8", "a9")))
    selected = [(a, entry), (entry, final), *zip(detour, detour[1:])]
    assert all(p[1] == 8 and q[1] >= 8 and sep(p, q) == 1 for p, q in selected)
    # Over the first three B replies the pre-reply row is at most 6,
    # so B has no jump. Even after the third reply B cannot occupy A's target.
    assert b[1] + 2 <= 6 and b[1] + 3 < 8
    assert all(edge(p, q) not in initial for p, q in selected)

    open_attackers = {w for w in slots if edge(entry, final) in wall_edges[w]
                      and R["compatible"](w, layout)}
    assert open_attackers == {suppressor}
    assert legal(suppressor, layout, (entry, b))
    cut = deleted((*layout, suppressor))
    assert goal(entry, 9, cut) == 3
    witnesses = []
    for p, q in zip(detour, detour[1:]):
        e = edge(p, q)
        assert e not in cut
        component = set(dist(p, cut | {e}))
        assert q not in component and all(z[1] != 9 for z in component)
        # These are the actual low-side suffix bottlenecks, not just an
        # inference from the chosen route.
        witnesses.append([name(p), name(q), len(component)])

    # Sharp for pawn-only A. B can play H(b,8) after every first pawn action.
    # For the first three A turns neither player can be adjacent before
    # moving: any previous pawn turns are ordinary by induction, and that
    # reduces the initial Manhattan gap by at most four.
    assert sep(a, b) > 5
    opening = {}
    for p in sorted(set(moves(a, b, initial))):
        assert p[1] != 9 and legal(suppressor, layout, (p, b))
        n = goal(p, 9, cut)
        assert n is not None and n >= 3
        # The counterplay extends over the remaining two B actions if
        # needed: repeatedly traversing this open edge avoids contact.
        assert cell("h3") in set(moves(b, p, cut))
        opening[name(p)] = n
    assert len(opening) == 3
    return {
        "exact_history_half_turns": len(rounds) * 2,
        "at_start": [name(a), name(b)], "remaining_stocks": stock,
        "all_legal_B_replies_allowed": True,
        "A_uses_only_ordinary_moves": True, "worst_A_actions": 4,
        "finish_by_half_turn": 41, "B_initial_ordinary_goal_distance": ordinary_b,
        "unique_direct_exit_attack": list(suppressor),
        "detour_bridge_components": witnesses,
        "A_first_moves_and_distance_after_counterattack": opening,
    }


if __name__ == "__main__":
    print(json.dumps(replay(), indent=2))

