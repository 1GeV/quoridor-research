"""Screen short, protected entries after the three remaining replies to d5."""
from collections import Counter, deque
from functools import lru_cache
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
BASE = run_path(str(HERE / "200-verify-ve3-pawn-first-one-spend.py"))
GRAPH, ACTIONS, RULES, REPLAY, CELL, NAME, load = BASE["MODEL"], *(BASE[key] for key in
    ("ACTIONS", "RULES", "REPLAY", "CELL", "NAME", "load"))
OUT = HERE / "245-d5-three-blockers-approach-check.json"
TARGETS = tuple(map(CELL, ("c5", "b5")))
STEPS = 9
MAX_VISITS = 900


def prepare(board, targets):
    closed = RULES["closed"](board)
    adjacency = {q: GRAPH["neighbors"](q, closed) for q in RULES["NEIGHBORS"]}
    cuts = [(RULES["rules"]["EDGES"][slot], RULES["goal_component"](trial, 9),
             RULES["goal_component"](trial, 1))
            for slot, trial in RULES["wall_layouts"](board)]
    distances = dict.fromkeys(targets, 0)
    queue = deque(distances)
    while queue:
        point = queue.popleft()
        for move in adjacency[point]:
            if move not in distances:
                distances[move] = distances[point] + 1
                queue.append(move)

    @lru_cache(maxsize=2048)
    def unsafe(a, possible):
        return frozenset(edge for edges, goal_a, goal_b in cuts
                         if a in goal_a and possible & goal_b for edge in edges)

    return closed, adjacency, distances, unsafe


def find_path(state, targets=TARGETS):
    a, b, turn, stocks, board = state
    closed, adjacency, distances, unsafe = prepare(board, targets)
    budget = Counter()

    def extend(path, possible, blocked, defender_turn):
        budget["visits"] += 1
        if budget["visits"] > MAX_VISITS:
            return None
        at = path[-1]
        if at in targets:
            return path
        if len(path) > STEPS:
            return None
        if defender_turn:
            if stocks[1]:
                blocked = blocked | unsafe(at, possible)
            possible = frozenset(GRAPH["project"](possible, at, closed))
        if at in possible or any(q[1] == 1 for q in possible):
            return None
        for q in sorted(adjacency[at], key=lambda q: (distances.get(q, 81), q)):
            if (q[1] == 9 or q in path or q in possible or GRAPH["EDGE"](at, q) in blocked
                    or distances.get(q, 81) + len(path) > STEPS):
                continue
            result = extend((*path, q), possible, blocked, True)
            if result:
                return result
        return None

    return extend((a,), frozenset({b}), frozenset(), bool(turn)), budget["visits"]


def check(state, path, targets=TARGETS):
    a, b, turn, stocks, board = state
    assert path[0] == a and path[-1] in targets and 2 <= len(path) <= STEPS + 1
    closed = RULES["closed"](board)
    possible = {b}
    indexes = range(len(path) - 1)
    for i in indexes:
        here, dest = path[i:i + 2]
        assert here not in possible and dest[1] != 9
        edges = GRAPH["path_edges"](path[i:])
        assert not closed & edges
        if i or turn:
            if stocks[1]:
                GRAPH["check_cuts"](board, edges, here, possible)
            possible = GRAPH["project"](possible, here, closed)
        assert dest not in possible and all(q[1] > 1 for q in possible)
    return sorted(map(NAME, possible))


def verify(saved=None):
    source = load("244-d5-wall-first-stock-transfer-check.json")
    history = source["history"]
    starts = ACTIONS(REPLAY(history))
    out = {}
    for wall in sorted(source["open"]):
        entry = starts[wall]
        choices = {"none": entry}
        for option, after in sorted(ACTIONS(entry).items()):
            if option[0] in "HV":
                choices[option] = after
        if saved is None:
            selected, visits = {}, 0
            for option, situation in choices.items():
                path, visits_here = find_path(situation)
                visits += visits_here
                if path:
                    selected[option] = " ".join(map(NAME, path))
        else:
            selected = {key: row["route"] for key, row in saved["cases"][wall]["covered"].items()}
            visits = saved["cases"][wall]["discovery_visits"]
        checked = {}
        for option, route in selected.items():
            path = GRAPH["path_cells"](route)
            checked[option] = {"route": route, "envelope_before_last_B_reply": check(choices[option], path)}
        out[wall] = {"setup_choices": len(choices), "covered": checked, "discovery_visits": visits}
    return {"history": history, "route_step_cap": STEPS, "visit_cap_per_choice": MAX_VISITS, "cases": out}


def main():
    assert not sys.flags.optimize
    record = sys.argv[1:] == ["--record"]
    assert record or not sys.argv[1:]
    saved = None if record else load(OUT.name)
    result = verify(saved)
    if record:
        OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    else:
        assert saved == result
    for wall, data in result["cases"].items():
        print(wall, data["setup_choices"], "setups", data["discovery_visits"], "visits",
              {prep: row["route"] for prep, row in data["covered"].items()})


if __name__ == "__main__":
    main()
