"""Check a fixed route while overestimating all defender jumps."""
from functools import lru_cache
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
ROOF = run_path(str(HERE / "89-check-after-c7-projected-finishes.py"))
PROJECT_PAWNS = run_path(str(HERE / "frontier-route-check.py"))["projected_b_pawns"]
REF = ROOF["REF"]
EDGE = ROOF["EDGE"]
NEIGHBORS = ROOF["NEIGHBORS"]
WALL_CUTS = ROOF["WALL_CUTS"]
EDGES = REF["rules"]["EDGES"]


@lru_cache(maxsize=1024)
def wall_footprint(layout):
    return frozenset().union(*(EDGES[slot] for slot, _ in REF["wall_layouts"](layout)))


def verify_route(position, route):
    a, b, turn, _, layout = position
    assert route[0] == a and route[-1][1] == 9
    assert all(n in NEIGHBORS[p] for p, n in zip(route, route[1:]))
    base = REF["closed"](layout)
    route_edges = tuple(EDGE(p, n) for p, n in zip(route, route[1:]))
    if any(e in base for e in route_edges):
        return False

    defenders = {b}
    # After any wall compatible with the reference layout, new pawn
    # destinations could only be diagonals with a newly closed straight
    # test. The projection already includes every surviving ordinary or
    # straight move. It uses the open edge for approach to the other pawn.
    possible_closed = frozenset()
    for i, (current, dest) in enumerate(zip(route, route[1:])):
        if turn == 1:
            if current in defenders:
                return False
            remaining = frozenset(route_edges[i:])
            for _, trial in WALL_CUTS(layout, remaining):
                if (current in REF["goal_component"](trial, 9)
                        and defenders & REF["goal_component"](trial, 1)):
                    return False
            defenders |= {q for p in defenders
                          for q in PROJECT_PAWNS(p, current, base, possible_closed)}
            possible_closed = wall_footprint(layout)
        if dest in defenders or any(p[1] == 1 for p in defenders):
            return False
        turn = 1
    return True
