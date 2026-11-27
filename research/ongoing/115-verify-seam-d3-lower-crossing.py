"""Verify forced progress from the exact c4/d3 contact position."""
from collections import defaultdict
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
STAGE_114 = run_path(str(HERE / "114-verify-seam-two-wall-pawn-repairs.py"))
GRAPH, RULES, CELL, NAME, PROBE = (STAGE_114[key] for key in
                                           ("GRAPH", "RULES", "CELL", "NAME", "PROBE"))
BASE = PROBE["R"]["BASE"]
ACTIONS = BASE["ACTIONS"]
OUTPUT = HERE / "115-seam-d3-lower-crossing-check.json"


def progress(state, route):
    a, b, turn, stocks, layout = state
    path = GRAPH["path_cells"](route)
    assert turn == 0 and path[0] == a and path[-1] == CELL("b7")
    defenders = {b}
    closed = RULES["closed"](layout)
    assert not GRAPH["path_edges"](path) & closed
    for index, (current, dest) in enumerate(zip(path, path[1:])):
        assert not {current, dest} & defenders
        assert all(p[1] > 1 for p in defenders)
        if dest == path[-1]:
            assert index == len(path) - 2
            break
        required = GRAPH["path_edges"](path[index + 1:])
        if stocks[1]:
            GRAPH["check_cuts"](layout, required, dest, defenders)
        defenders = GRAPH["project"](defenders, dest, closed)
    return sorted(map(NAME, defenders))


def exact_exchange(state, move):
    child = ACTIONS(state)[move]
    assert isinstance(child, tuple)
    replies = ACTIONS(child)
    assert replies and all(isinstance(s, tuple) for s in replies.values())
    return replies


def main():
    assert not sys.flags.optimize
    prior = json.loads(STAGE_114["OUTPUT"].read_text(encoding="utf-8"))
    history = prior["repairs"]["Hc5/Vb4"]["remaining_history"]
    state = BASE["REPLAY"](history)
    assert len(history) == 56 and state[:4] == (CELL("c4"), CELL("d3"), 0, (3, 2))

    first = exact_exchange(state, "c3")
    first_routes = {label: progress(child, "c3 b3 b4 b5 b6 b7")
                    for label, child in first.items() if label != "b3"}
    second = exact_exchange(first["b3"], "b4")
    second_routes = {label: progress(child, "b4 b5 b6 b7")
                     for label, child in second.items() if label != "b5"}
    third = exact_exchange(second["b5"], "b6")
    third_routes = {label: progress(child, "b6 b7")
                    for label, child in third.items() if label != "b7"}
    fourth = exact_exchange(third["b7"], "b8")
    winning = {}
    exceptions = {"Ha8": "b8 c8 c9", "Hb8": "b8 a8 a9"}
    for label, child in fourth.items():
        if label in exceptions:
            route = exceptions[label]
            GRAPH["verify_finish"](child[4], GRAPH["path_cells"](route), {child[1]},
                                   b_has_walls=child[3][1] > 0)
            winning[label] = {"route": route, "bound": 3}
        else:
            a, b, _, _, layout = child
            goal = sorted(map(NAME, (q for q in RULES["movable"](a, b, RULES["closed"](layout)) if q[1] == 9)))
            assert goal and "A-wins" in ACTIONS(child)
            winning[label] = {"legal_goal_destinations": goal, "bound": 1}
    assert [len(part) for part in (first, second, third, fourth)] == [79, 80, 81, 84]

    record = [
        {"A_action": "c3", "B_reply_continuing_jump_line": "b3",
         "route_after_other_replies": "c3 b3 b4 b5 b6 b7", "B_squares_at_b7_by_reply": first_routes},
        {"A_action": "b4", "B_reply_continuing_jump_line": "b5",
         "route_after_other_replies": "b4 b5 b6 b7", "B_squares_at_b7_by_reply": second_routes},
        {"A_action": "b6", "B_reply_continuing_jump_line": "b7",
         "route_after_other_replies": "b6 b7", "B_squares_at_b7_by_reply": third_routes},
        {"A_action": "b8", "winning_replies": winning},
    ]
    endpoints = defaultdict(set)
    for row in record[:3]:
        for labels in row["B_squares_at_b7_by_reply"].values():
            endpoints[row["A_action"]].update(labels)
    result = {"history": history, "policy": record, "bound": 11,
              "B_projected_squares_at_b7": {key: sorted(value) for key, value in endpoints.items()}}
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print("Verified A to b7 or a win within eleven half-turns. Checked 324 exact defender replies.")


if __name__ == "__main__":
    main()

