"""Check the bridge corridor and exact contact witness in the H(c,3) branch."""
from collections import deque
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
CORRIDOR = run_path(str(HERE / "176-verify-d6-hc3-b5-corridor.py"))
ACTIONS, CELL, NAME, REPLAY, load, GRAPH, RULES = (
    CORRIDOR[key] for key in ("ACTIONS", "CELL", "NAME", "REPLAY", "load", "GRAPH", "RULES")
)
OUT = HERE / "179-d6-contact-corridor-check.json"


def graph_distances(start, closed):
    distances = {start: 0}
    queue = deque([start])
    while queue:
        point = queue.popleft()
        for neighbor in GRAPH["neighbors"](point, closed):
            if neighbor not in distances:
                distances[neighbor] = distances[point] + 1
                queue.append(neighbor)
    return distances


def theorem_data():
    d = load(CORRIDOR["OUTPUT"].name)
    history = d["history"][:-4] + ["f4", "e6", "f5", "e5"]
    state = REPLAY(history)
    baseline = REPLAY(d["history"])
    assert len(history) == 49
    assert state[:4] == (CELL("e5"), CELL("f5"), 1, (3, 2))
    assert state[4] == baseline[4]
    path = GRAPH["path_cells"]("e5 e4 e3 d3 c3 b3 b4")
    closed = RULES["closed"](state[4])
    assert len(set(path)) == 7
    assert set(path).isdisjoint({CELL("b5"), CELL("c4")})
    assert all(a[1] not in {1, 9} for a in path)
    assert all(GRAPH["neighbors"](v, closed) == {path[i - 1], path[i + 1]}
               for i, v in enumerate(path) if 0 < i < len(path) - 1)
    b4 = path[-1]
    exits = {CELL("b5"), CELL("c4")}
    assert GRAPH["neighbors"](b4, closed) == exits | {path[-2]}
    bridges = []
    for i, (here, following) in enumerate(zip(path, path[1:])):
        edge = GRAPH["EDGE"](here, following)
        assert edge not in closed
        before = graph_distances(here, closed | {edge}).keys()
        assert set(path[:i + 1]) <= before
        assert not set(path[i + 1:]) & before
        assert all(q[1] != 9 for q in before)
        bridges.append({"edge": [NAME(here), NAME(following)], "A_side_size": len(before)})
    exit_edges = frozenset(GRAPH["EDGE"](b4, e) for e in exits)
    no_exit = graph_distances(b4, closed | exit_edges).keys()
    assert set(path) <= no_exit
    assert exits.isdisjoint(no_exit) and all(q[1] != 9 for q in no_exit)

    # A starts at e5. Six defender turns precede six ordinary A steps.
    horizon = len(path) - 1
    b_distance = min(n for q, n in graph_distances(state[1], closed).items() if q[1] == 1)
    assert 2 * horizon < b_distance == 17

    # Diagonal occupation of e4 is a concrete failure of the fixed ordinary
    # route. The exact contact continuation illustrates the progress policy.
    contact = history + ["e4", "e3", "d3", "c3", "b3", "b4"]
    assert "e4" in ACTIONS(state)
    after_diagonal = REPLAY(history + ["e4"])
    assert after_diagonal[:3] == (CELL("e5"), CELL("e4"), 0)
    assert "e4" not in ACTIONS(after_diagonal)
    assert REPLAY(contact)[:4] == (CELL("b4"), CELL("b3"), 1, (3, 2))

    return {"history": history, "protected_path": list(map(NAME, path)),
            "targets": sorted(map(NAME, exits | {b4})), "shortest_B_ordinary_distance": b_distance,
            "bridge_checks": bridges, "arrival_deadline": len(history) + 2 * horizon,
            "example_contact_history": contact}


def main():
    assert sys.flags.optimize == 0
    result = theorem_data()
    if sys.argv[1:] == ["--record"]:
        OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    else:
        assert not sys.argv[1:] and load(OUT.name) == result
    print("Six bridges and the final exit pair verified. Deadline", result["arrival_deadline"])


if __name__ == "__main__":
    main()
