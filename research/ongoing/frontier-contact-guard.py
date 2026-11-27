"""Find guarded pawn routes while allowing projected contact and jumps."""
from collections import deque
from functools import lru_cache
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
G = run_path(str(HERE / "frontier-vb7-c6-guarded-routes.py"))
ROOF = run_path(str(HERE / "91-b7-contact-projection.py"))
RULES = G["RULES"]
ADJ, EDGE, CLOSED, EDGES, CAN_GUARD = (G[k] for k in
                                     ("ADJ", "EDGE", "CLOSED", "EDGES", "can_guard"))
PROJECT = ROOF["PROJECT_PAWNS"]
COMPONENT, EDGE_SLOTS, COMPATIBLE, ORDER = (G[name] for name in
    ("COMPONENT", "SLOTS_FOR_EDGE", "COMPATIBLE", "ORDER"))


@lru_cache(maxsize=48000)
def route_cut_components(layout, source, target):
    candidates = []
    for wall in EDGE_SLOTS[EDGE(source, target)]:
        if COMPATIBLE(wall, layout):
            trial = tuple(sorted((*layout, wall), key=ORDER))
            if source in COMPONENT(trial, 9):
                candidates.append(COMPONENT(trial, 1))
    return tuple(candidates)


@lru_cache(maxsize=4096)
def possibly_closed(layout):
    return frozenset().union(*(EDGES[wall] for wall, _ in RULES["wall_layouts"](layout)))


def route_search(state, length_limit=12, node_limit=2500, both_routes=False):
    runner, opponent, turn, stock, layout = state
    blocked = CLOSED(layout)
    changeable = possibly_closed(layout) if stock[1] else frozenset()
    todo = deque([((runner,), frozenset((opponent,)))])
    # Earlier arrival with a subset of possible B cells dominates. Every later
    # projection can use the full wall union, even before B has placed a wall.
    seen = {runner: [(0, frozenset((opponent,)))]}
    popped = 0
    while todo and popped < node_limit:
        path, defenders = todo.popleft()
        popped += 1
        source = path[-1]
        step = len(path) - 1
        if step >= length_limit:
            continue
        if step or turn:
            if source in defenders:
                continue
            defenders |= frozenset(q for p in defenders for q in
                                   PROJECT(p, source, blocked, changeable))
        if any(q[1] == 1 for q in defenders):
            continue
        for target in ADJ[source]:
            if target in defenders or EDGE(source, target) in blocked:
                continue
            if stock[1] and (step or turn):
                if both_routes:
                    if any(defenders & goal_component
                           for goal_component in route_cut_components(layout, source, target)):
                        continue
                elif not CAN_GUARD(layout, source, target):
                    continue
            if target[1] == 9:
                return (*path, target)
            visits = seen.setdefault(target, [])
            if any(previous <= step + 1 and possible <= defenders
                   for previous, possible in visits):
                continue
            visits.append((step + 1, defenders))
            todo.append(((*path, target), defenders))
    return None


def verify_route(state, route, both_routes=False):
    a, b, side, stock, layout = state
    assert route[0] == a and route[-1][1] == 9
    blocked = CLOSED(layout)
    walls = RULES["wall_layouts"](layout) if stock[1] else ()
    wall_edits = frozenset(e for wall, _ in walls for e in EDGES[wall])
    defenders = {b}
    for i, (u, v) in enumerate(zip(route, route[1:])):
        assert u[1] != 9 and v in ADJ[u] and EDGE(u, v) not in blocked
        if i or side:
            assert u not in defenders
            # Always include the option of staying in place. This makes
            # every actual B wall reply a member of the pawn projection.
            if side and i == 0:
                exact = RULES["movable"](b, u, blocked)
                defenders.update(exact)
            else:
                defenders |= {q for p in defenders for q in PROJECT(p, u, blocked, wall_edits)}
            for wall, trial in walls:
                if EDGE(u, v) in EDGES[wall] and u in RULES["goal_component"](trial, 9):
                    assert both_routes and not (defenders & RULES["goal_component"](trial, 1))
        assert v not in defenders and all(p[1] != 1 for p in defenders)


def find_leaf(state, both_routes=False):
    direct = route_search(state, both_routes=both_routes)
    if direct:
        return {"guard": None, "route": list(map(G["NAME"], direct)), "projected": True, **({"both_routes": True} if both_routes else {})}
    for wall in G["WEST_ROOF"]:
        reserved = G["place"](state, wall)
        if reserved:
            direct = route_search(reserved, both_routes=both_routes)
            if direct:
                return {"guard": wall[0] + G["NAME"](wall[1:]),
                        "route": list(map(G["NAME"], direct)), "projected": True, **({"both_routes": True} if both_routes else {})}
    return None
