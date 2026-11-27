"""Check the Stage 119 route policy with exact goal tests only when needed."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
PRIOR = run_path(str(HERE / "119-verify-seam-pocket-transfer.py"))
STAGE118, RULES, GRAPH, CELL, NAME, PREFIX, WALL_EDGES, PROBE = (
    PRIOR[key] for key in ("STAGE118", "RULES", "GRAPH", "CELL", "NAME", "PREFIX", "WALL_EDGES", "PROBE"))
B5, C5 = PRIOR["B5"], PRIOR["C5"]
SLOTS, PARSE, LABEL = PRIOR["SLOTS"], PRIOR["PARSE"], PRIOR["label"]
SLOT = {LABEL(slot): slot for slot in SLOTS}
CONFLICTS = {name: {LABEL(other) for other in SLOTS if not RULES["compatible"](slot, (other,))}
             for name, slot in SLOT.items()}
MASK = {(x, y): 1 << ((y - 1) * 9 + x - 1) for y in range(1, 10) for x in range(1, 10)}
EAST_MASK = sum(MASK[x, y] for x, y in MASK if x < 9)
NORTH_MASK = sum(MASK[x, y] for x, y in MASK if y < 9)
GOALS = {1: (1 << 9) - 1, 9: ((1 << 9) - 1) << 72}
EDGE_MASK = {edge: (0 if edge[0][1] == edge[1][1] else 1, MASK[min(edge)])
             for edge in {edge for cuts in WALL_EDGES.values() for edge in cuts}}


def wall_mask(edges):
    closed = [0, 0]
    for edge in edges:
        index, bit = EDGE_MASK[edge]
        closed[index] |= bit
    return tuple(closed)


SLOT_MASK = {name: wall_mask(WALL_EDGES[slot]) for name, slot in SLOT.items()}


def overlay(first, second):
    return first[0] | second[0], first[1] | second[1]


@lru_cache(maxsize=24000)
def goal_component(closed, goal):
    horizontal = EAST_MASK & ~closed[0]
    vertical = NORTH_MASK & ~closed[1]
    reached = GOALS[goal]
    while True:
        enlarged = (reached | ((reached & horizontal) << 1) | ((reached >> 1) & horizontal)
                    | ((reached & vertical) << 9) | ((reached >> 9) & vertical))
        if enlarged == reached:
            return reached
        reached = enlarged


def square_mask(squares):
    return sum(MASK[square] for square in squares)


def cross_check(layout, closed):
    for goal in (1, 9):
        actual = square_mask(RULES["goal_component"](layout, goal))
        assert goal_component(closed, goal) == actual


def route_edges(route):
    return GRAPH["path_edges"](tuple(map(CELL, route.split())))


def leaf(layout, defenders, policy):
    repair = policy["A_wall"]
    route = route_edges(policy["route"])
    detour = set()
    if repair:
        for witness in policy["wall_witness"]["detours"]:
            detour.update(GRAPH["path_edges"](tuple(map(CELL, witness))))
    closed = wall_mask(RULES["closed"](layout))
    cross_check(layout, closed)
    if repair:
        cross_check(GRAPH["add_wall"](layout, repair), overlay(closed, SLOT_MASK[repair]))
    return (closed, square_mask(defenders), repair, wall_mask(route), wall_mask(detour))


def compatible(hidden, observed):
    return not hidden & CONFLICTS[observed]


def intersects(first, second):
    return (first[0] & second[0]) or (first[1] & second[1])


def feasible_leaf(entry, hidden, hidden_mask, counts):
    ref, defenders, repair, route, detours = entry
    observed_refs_valid = not (intersects(hidden_mask, route)
                               or (repair and repair not in hidden and not compatible(hidden, repair)))
    if observed_refs_valid:
        if repair is None or repair in hidden or not intersects(hidden_mask, detours):
            return True
    # The current graph is exact here. Filter out impossible defender squares
    # using present reachability before testing a proposed placement.
    ready = overlay(ref, hidden_mask)
    if not goal_component(ready, 9) & MASK[B5]:
        return True
    viable_b = defenders & goal_component(ready, 1)
    if not viable_b:
        return True
    if not observed_refs_valid:
        return False
    afterwards = overlay(ready, SLOT_MASK[repair])
    counts["exact_leaf_wall_tests"] += 1
    return (bool(goal_component(afterwards, 9) & MASK[B5])
            and viable_b & ~goal_component(afterwards, 1) == 0)


def read_json(filename):
    return json.loads((HERE / filename).read_text(encoding="utf-8"))


def main():
    assert not sys.flags.optimize
    repair = STAGE118["BASE"]["REPLAY"](PREFIX)
    layout = repair[4]
    defenders = {repair[1]}
    for _ in range(4):
        defenders = {q for b in defenders for q in GRAPH["neighbors"](b, RULES["closed"](layout))}
    cross_check(layout, wall_mask(RULES["closed"](layout)))
    stage118 = read_json("118-seam-hidden-wall-family-check.json")
    stage119 = read_json("119-seam-pocket-transfer-check.json")
    audit = read_json("113-seam-two-wall-pawn-transfer-check.json")
    assert stage118["prefix"] == stage119["prefix"] == audit["prefix"] == PREFIX
    menu = stage118["B_wall_policy"]
    observations = {reply: (board, squares) for reply, board, squares in PROBE["replies"](B5, layout, defenders)
                    if reply != "pawn"}
    assert observations.keys() == menu.keys()
    leaves = {reply: leaf(board, squares, menu[reply])
              for reply, (board, squares) in observations.items() if reply != "Ha7"}
    with_ha7, squares = observations["Ha7"]
    PRIOR["pocket_check"](with_ha7, squares)
    guarded = GRAPH["add_wall"](with_ha7, "Vb8")
    followup = {reply: leaf(board, possible, menu["Ha7"]["responses"][reply])
                for reply, board, possible in PROBE["replies"](B5, guarded, squares)}
    assert followup.keys() == menu["Ha7"]["responses"].keys()
    counts, failures = Counter(), Counter()
    proven, remaining = [], {}
    for row in audit["layout_audit"]:
        if row["first_A_start"] != "b5":
            continue
        pair = tuple(row["walls"])
        hidden = set(pair)
        hidden_mask = overlay(SLOT_MASK[pair[0]], SLOT_MASK[pair[1]])
        for reply in observations:
            if not compatible(hidden, reply):
                continue
            if reply != "Ha7":
                if feasible_leaf(leaves[reply], hidden, hidden_mask, counts):
                    continue
                failure = reply
            elif "Vb8" in hidden:
                # Its wall turn and the following B turn are unnecessary.
                # The grouped pawn branch includes a stay at the initial B square.
                if feasible_leaf(followup["pawn"], hidden, hidden_mask, counts):
                    continue
                failure = "Ha7/already Vb8"
            elif not compatible(hidden, "Vb8"):
                visible = wall_mask(RULES["closed"](with_ha7))
                graph = overlay(visible, hidden_mask)
                if not goal_component(graph, 9) & MASK[B5] or not goal_component(graph, 1) & square_mask(squares):
                    continue
                failure = "Ha7/blocked Vb8"
            else:
                for second, entry in followup.items():
                    if second != "pawn" and not compatible(hidden, second):
                        continue
                    if not feasible_leaf(entry, hidden, hidden_mask, counts):
                        failure = f"Ha7/{second}"
                        break
                else:
                    continue
            failures[failure] += 1
            remaining["/".join(pair)] = failure
            break
        else:
            proven.append(pair)
    assert set(map(tuple, stage119["covered_pairs"])) <= set(proven)
    assert len(proven) + len(remaining) == 2834
    report = {"prefix": PREFIX, "covered_pairs": proven, "full_rule_layout_count": len(proven),
              "deadline": 79, "remaining_pairs": remaining, "first_failed_policy_tests": failures,
              "counts": counts}
    (HERE / "120-seam-exact-leaf-transfer-check.json").write_text(json.dumps(report, indent=2) + "\n",
                                                                 encoding="utf-8")
    print("Covered", len(proven), "of 2834. Exact tests:", dict(counts), "Failures:", dict(failures))


if __name__ == "__main__":
    main()

