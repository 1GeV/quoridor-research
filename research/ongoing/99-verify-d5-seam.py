"""Check the route-legality cuts in the d5 / V(c,4) opening branch."""
from collections import deque
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
BASE = run_path(str(HERE / "98-replay-c5-complete.py"))
RULES = BASE["BASE"]["RULES"]["REF"]
ACTION = BASE["ACTIONS"]
REPLAY = BASE["REPLAY"]
CELL = RULES["parse_cell"]
WALL = RULES["parse_wall"]
EDGE = RULES["edge"]
NEIGHBORS = RULES["NEIGHBORS"]
SLOTS = RULES["rules"]["SLOTS"]
WALL_EDGES = RULES["rules"]["EDGES"]


def square(point):
    return chr(96 + point[0]) + str(point[1])


def path_to_row(layout, start, goal):
    closed = RULES["closed"](layout)
    parent = {start: None}
    pending = deque([start])
    while pending:
        at = pending.popleft()
        if at[1] == goal:
            path = []
            while at is not None:
                path.append(square(at))
                at = parent[at]
            return path[::-1]
        for dest in NEIGHBORS[at]:
            if dest not in parent and EDGE(at, dest) not in closed:
                parent[dest] = at
                pending.append(dest)
    return None


def cut(layout, first, second):
    edge = EDGE(CELL(first), CELL(second))
    assert edge not in RULES["closed"](layout)
    ruled_out = {}
    for slot in SLOTS:
        if edge not in WALL_EDGES[slot]:
            continue
        name = slot[0] + square(slot[1:])
        if not RULES["compatible"](slot, layout):
            ruled_out[name] = {"conflict": True}
            continue
        trial = tuple(sorted((*layout, slot), key=RULES["wall_index"]))
        row9 = RULES["goal_component"](trial, 9)
        row1 = RULES["goal_component"](trial, 1)
        a_lost = set(NEIGHBORS) - row9
        b_lost = set(NEIGHBORS) - row1
        eastern = {(column, row) for column in range(4, 10) for row in range(3, 9)}
        assert eastern <= a_lost & b_lost
        ruled_out[name] = {"disconnected_from_row9": sorted(map(square, a_lost)),
                            "disconnected_from_row1": sorted(map(square, b_lost))}
    assert len(ruled_out) == 2
    return ruled_out


def main():
    assert not sys.flags.optimize
    prefix = BASE["LOAD"]("98-c5-complete-check.json")["history"][:-2]
    original = REPLAY(prefix)
    assert original[:4] == (CELL("d5"), CELL("f4"), 1, (4, 5))
    defender_replies = ACTION(original)
    assert len(defender_replies) == 95
    closed_entries = []
    for label, state in defender_replies.items():
        assert isinstance(state, tuple)
        a, b, _, _, layout = state
        if CELL("c5") not in RULES["movable"](a, b, RULES["closed"](layout)):
            closed_entries.append(label)
    assert closed_entries == ["Vc4"]
    post = defender_replies["Vc4"]
    ordinary_before = [path_to_row(original[4], original[i], (9, 1)[i]) for i in range(2)]
    ordinary_after = [path_to_row(post[4], post[i], (9, 1)[i]) for i in range(2)]
    assert [len(p) - 1 for p in ordinary_before] == [5, 14]
    assert [len(p) - 1 for p in ordinary_after] == [9, 16]

    seam = cut(post[4], "d3", "c3")
    west = cut(post[4], "c4", "c5")
    assert set(seam) == {"Vc2", "Vc3"} and set(west) == {"Hb4", "Hc4"}
    edges = [("d4", "d3"), ("c3", "c4"), ("c5", "c6")]
    attacks = {}
    after_d4 = ACTION(post)["d4"]
    for label, child in ACTION(after_d4).items():
        if label[0] not in "HV":
            continue
        removed = WALL_EDGES[WALL(label)]
        issues = [f"{p}-{q}" for p, q in edges if EDGE(CELL(p), CELL(q)) in removed]
        if issues:
            attacks[label] = issues
    assert attacks == {"Hc3": ["d4-d3", "c3-c4"],
                       "Hc5": ["c5-c6"], "Hd3": ["d4-d3"]}
    result = {"history": prefix, "replies": len(defender_replies), "B_blocks_c5": closed_entries,
              "A_and_B_routes_before_Vc4": ordinary_before, "A_and_B_routes_after_Vc4": ordinary_after,
              "cuts_of_d3_c3": seam, "cuts_of_c4_c5": west,
              "legal_walls_after_A_d4_attacking_other_route_edges": attacks}
    (HERE / "99-d5-seam-check.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print("Verified V(c,4), the two protected edges, and the three legal cuts.")


if __name__ == "__main__":
    main()
