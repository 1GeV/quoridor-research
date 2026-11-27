"""Verify the unique western gateway in the three unsolved seam branches."""
from collections import deque
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
BASE = run_path(str(HERE / "200-verify-ve3-pawn-first-one-spend.py"))
GRAPH = BASE["MODEL"]
ACTIONS, RULES, REPLAY, CELL, NAME, load = (
    BASE[key] for key in ("ACTIONS", "RULES", "REPLAY", "CELL", "NAME", "load")
)
OUT = HERE / "247-d5-western-gateway-check.json"
D3, C3 = map(CELL, ("d3", "c3"))
GATE = GRAPH["EDGE"](D3, C3)


def component(seed, deleted):
    reached = {seed}
    queue = deque(reached)
    while queue:
        point = queue.popleft()
        for other in GRAPH["neighbors"](point, deleted) - reached:
            reached.add(other)
            queue.append(other)
    return reached


def check_case(state):
    deleted = RULES["closed"](state[4])
    assert GATE not in deleted
    east = component(D3, deleted | {GATE})
    assert C3 not in east and state[0] in east and state[1] in east
    assert all(q[1] not in (1, 9) for q in east)
    west = set(RULES["NEIGHBORS"]) - east
    boundary = {GRAPH["EDGE"](point, q) for point in east
                for q in GRAPH["neighbors"](point, deleted) if q in west}
    assert boundary == {GATE}
    assert GRAPH["neighbors"](D3, deleted) - {C3} <= set(map(CELL, ("e3", "d4")))
    assert GRAPH["EDGE"](D3, CELL("d2")) in deleted
    assert GRAPH["EDGE"](C3, CELL("c2")) in deleted
    crossings = {}
    # Local edge subsets include every possible arrangement of future deletions.
    # Actual wall geometry and global reachability can only reduce the menu.
    shape = GRAPH["neighbors"](C3, deleted) - {D3}
    assert shape == set(map(CELL, ("b3", "c4")))
    for mask in range(1, 1 << len(shape)):
        neighbors = sorted(shape)
        removed = {GRAPH["EDGE"](C3, q) for i, q in enumerate(neighbors) if not (mask >> i & 1)}
        moves = set(RULES["movable"](D3, C3, deleted | removed)) & west
        assert moves == ({CELL("b3")} if CELL("b3") in shape - set().union(*removed) else {CELL("c4")})
        crossings["/".join(sorted(map(NAME, shape - set().union(*removed))))] = sorted(map(NAME, moves))
    for origin in GRAPH["neighbors"](D3, deleted) - {C3}:
        # If B stands on d3, approaching from e3 gives a straight jump to c3.
        # From d4, the immutable d3–d2 block gives the diagonal to c3.
        assert C3 in RULES["movable"](origin, D3, deleted)
    cutters = {}
    for label, trial in GRAPH["cut_trials"](state[4], {GATE}):
        assert D3 not in RULES["goal_component"](trial, 9)
        assert D3 not in RULES["goal_component"](trial, 1)
        cutters[label] = sorted(map(NAME, component(D3, RULES["closed"](trial))))
    return {"east": sorted(map(NAME, east)), "size": len(east), "crossings_at_contact": crossings,
            "wall_cutters": cutters, "d3_entrances": sorted(map(NAME, GRAPH["neighbors"](D3, deleted) - {C3}))}


def verify():
    frontier = load("244-d5-wall-first-stock-transfer-check.json")
    history = frontier["history"]
    before = REPLAY(history)
    menu = ACTIONS(before)
    assert set(frontier["open"]) == {"Hd3", "Hd4", "Vd4"}
    cases = {wall: check_case(menu[wall]) for wall in sorted(frontier["open"])}
    return {"history": history, "cases": cases}


def main():
    assert not sys.flags.optimize
    result = verify()
    if sys.argv[1:] == ["--record"]:
        OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    else:
        assert not sys.argv[1:] and load(OUT.name) == result
    print({key: (row["size"], row["d3_entrances"], sorted(row["wall_cutters"]))
           for key, row in result["cases"].items()})


if __name__ == "__main__":
    main()
