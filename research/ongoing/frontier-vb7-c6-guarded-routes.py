"""Replay the c6 frontier and search for fixed routes guarded by A's path rule."""
from collections import Counter, deque
from functools import lru_cache
from pathlib import Path
from runpy import run_path
import argparse
import json
import sys

HERE = Path(__file__).resolve().parent
FUNNEL = run_path(str(HERE / "frontier-vb7-c8-funnel.py"))
RULES = FUNNEL["RULES"]
CELL, WALL, NAME, LEGAL = (FUNNEL[k] for k in ("CELL", "WALL", "label", "legal"))
EDGE, ADJ, CLOSED, COMPONENT, LAYOUTS = (
    RULES[k] for k in ("edge", "NEIGHBORS", "closed", "goal_component", "wall_layouts"))
COMPATIBLE = RULES["compatible"]
EDGES = FUNNEL["EDGES"]
ORDER = RULES["wall_index"]
WEST_ROOF = tuple(WALL(label) for label in ("Va7", "Va8", "Vc5", "Hb5", "Va6", "Vb5", "Ha6", "Hc6"))


def frontier():
    history = json.loads((HERE / "frontier-vb7-c8-funnel.json").read_text("utf-8-sig"))["history"]
    pocket = CELL("e1"), CELL("e9"), 0, (10, 10), ()
    for action in history:
        pocket = LEGAL(pocket)[action]
    outcomes = {}
    for first, child in LEGAL(pocket).items():
        c7 = LEGAL(child)["c7"]
        for second, child_after_c7 in LEGAL(c7).items():
            c6 = LEGAL(child_after_c7)["c6"]
            outcomes.setdefault(c6, (first, second))
    assert len(outcomes) == 4070
    return history, outcomes


def edge_slots():
    result = {}
    for wall, edges in EDGES.items():
        for edge in edges:
            result.setdefault(edge, []).append(wall)
    return result


SLOTS_FOR_EDGE = edge_slots()


@lru_cache(maxsize=64000)
def can_guard(layout, source, target):
    edge = EDGE(source, target)
    for wall in SLOTS_FOR_EDGE[edge]:
        if COMPATIBLE(wall, layout):
            after = tuple(sorted((*layout, wall), key=ORDER))
            if source in COMPONENT(after, 9):
                return False
    return True


@lru_cache(maxsize=4096)
def distances(layout, start):
    blocked = CLOSED(layout)
    result = {start: 0}
    queue = deque([start])
    while queue:
        point = queue.popleft()
        for other in ADJ[point]:
            if other not in result and EDGE(point, other) not in blocked:
                result[other] = result[point] + 1
                queue.append(other)
    return result


def route(state, length_limit=12):
    runner, opponent, turn, stock, layout = state
    blocked = CLOSED(layout)
    distance = distances(layout, opponent)
    goal_clock = min(distance.get((x, 1), 82) for x in range(1, 10))
    limit = min(length_limit, goal_clock - turn)
    reached = {runner}
    queue = deque([(runner,)])
    while queue:
        path = queue.popleft()
        source = path[-1]
        step = len(path) - 1
        if step >= limit or distance.get(source, 82) <= step + turn + 1:
            continue
        for target in ADJ[source]:
            if target in reached or EDGE(source, target) in blocked:
                continue
            wall_can_intervene = stock[1] and (step or turn)
            if wall_can_intervene and not can_guard(layout, source, target):
                continue
            if target[1] == 9:
                return (*path, target)
            reached.add(target)
            queue.append((*path, target))
    return None


def verify_route(state, path):
    runner, opponent, turn, stock, layout = state
    assert path[0] == runner and path[-1][1] == 9
    initial_blocked = CLOSED(layout)
    ordinary = {opponent}
    guard_layouts = LAYOUTS(layout) if stock[1] else ()
    for step, (source, target) in enumerate(zip(path, path[1:])):
        assert source[1] != 9 and target in ADJ[source]
        edge = EDGE(source, target)
        assert edge not in initial_blocked
        if step or turn:
            open_neighbors = {other for other in ADJ[source]
                              if EDGE(source, other) not in initial_blocked}
            assert not (ordinary & (open_neighbors | {source}))
            ordinary |= {other for cell in ordinary for other in ADJ[cell]
                         if EDGE(cell, other) not in initial_blocked}
            for wall, after in guard_layouts:
                if edge in EDGES[wall]:
                    assert source not in COMPONENT(after, 9)
        assert all(cell[1] != 1 for cell in ordinary)
        assert target not in ordinary


def place(state, wall):
    runner, opponent, turn, stock, layout = state
    assert turn == 0 and stock[0]
    if not COMPATIBLE(wall, layout):
        return None
    after = tuple(sorted((*layout, wall), key=ORDER))
    if runner in COMPONENT(after, 9) and opponent in COMPONENT(after, 1):
        return runner, opponent, 1, (stock[0] - 1, stock[1]), after
    return None


def one_guard_route(state):
    direct = route(state)
    if direct:
        return (), state, direct
    for wall in WEST_ROOF:
        child = place(state, wall)
        if child:
            finish = route(child)
            if finish:
                return (wall,), child, finish
    return None


def main():
    assert not sys.flags.optimize
    parser = argparse.ArgumentParser()
    parser.add_argument("--adaptive-replies", type=int, default=0,
                        help="Explore this many unresolved B-turn representatives")
    parser.add_argument("--output", type=Path, default=HERE / "frontier-vb7-c6-guarded-routes.json")
    args = parser.parse_args()
    history, outcomes = frontier()
    routes = Counter()
    misses = []
    sampled = []
    for state, replies in outcomes.items():
        candidate = route(state)
        if candidate is None:
            misses.append(replies)
            if len(sampled) < args.adaptive_replies:
                wins = {}
                gaps = []
                for reply, child in LEGAL(state).items():
                    witness = None if isinstance(child, str) else one_guard_route(child)
                    if witness is None:
                        gaps.append(reply)
                        continue
                    walls, after, finish = witness
                    if walls:
                        action = walls[0][0] + NAME(walls[0][1:])
                        assert LEGAL(child)[action] == after
                    else:
                        action = None
                    verify_route(after, finish)
                    wins[reply] = {"wall": action, "route": list(map(NAME, finish))}
                sampled.append({"replies_to_c6": replies, "wins": wins, "gaps": gaps})
            continue
        verify_route(state, candidate)
        routes[" ".join(map(NAME, candidate))] += 1
    result = {"history_to_pocket": history, "frontier_size": len(outcomes),
              "verified_routes": dict(routes), "no_guarded_route": len(misses),
              "adaptive_samples": sampled}
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({**result, "adaptive_samples": [
        {"replies_to_c6": row["replies_to_c6"], "wins": len(row["wins"]),
         "gaps": len(row["gaps"])} for row in sampled]}, indent=2))


if __name__ == "__main__":
    main()
