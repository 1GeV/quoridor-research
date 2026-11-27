"""Refine the two-wall scheduling audit with explicit repairs for its four exceptions."""
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
PROBE = run_path(str(HERE / "111-probe-seam-vb4.py"))
GRAPH = PROBE["G"]
RULES = PROBE["F"]
CELL, NAME = PROBE["CELL"], PROBE["NAME"]
OUTPUT = HERE / "114-seam-two-wall-pawn-repairs-check.json"
REPAIRS = (
    (("Ha8", "Vb5"), "Vb7", "c5 c6 c7 c8 c9"),
    (("Va7", "Vb5"), "c4", "c4 b4 b5 b6 b7 b8 b9"),
    (("Va8", "Vb5"), "Ha7", "c5 c6 c7 c8 c9"),
)


def path_plan(pivot, layout, defenders, plan):
    repair, route = plan
    if repair:
        layout = PROBE["wall"](pivot, layout, defenders, repair)
        assert layout is not None
    path = GRAPH["path_cells"](route)
    assert path[0] == pivot
    if repair:
        GRAPH["check_cuts"](layout, GRAPH["path_edges"](path), pivot, defenders)
        defenders = GRAPH["project"](defenders, pivot, RULES["closed"](layout))
    GRAPH["verify_finish"](layout, path, defenders, b_has_walls=True)
    return 2 * len(path) - 3 + 2 * bool(repair)


def first_action(pair, reference, defenders, action):
    layout = reference
    for wall in pair:
        layout = GRAPH["add_wall"](layout, wall)
    defenders = defenders & RULES["goal_component"](layout, 1)
    assert defenders
    c5 = CELL("c5")
    if action[0] in "HV":
        layout = PROBE["wall"](c5, layout, defenders, action)
        assert layout is not None
        pivot = c5
    else:
        pivot = CELL(action)
        assert pivot in GRAPH["neighbors"](c5, RULES["closed"](layout))
    closed = RULES["closed"](layout)
    assert not defenders & (GRAPH["neighbors"](pivot, closed) | {pivot})
    next_defenders = {dest for b in defenders for dest in GRAPH["neighbors"](b, closed)}
    assert all(b[1] > 1 for b in next_defenders)
    return pivot, layout, next_defenders


def main():
    assert not sys.flags.optimize
    prior = json.loads((HERE / "113-seam-two-wall-pawn-transfer-check.json").read_text(encoding="utf-8"))
    initial = PROBE["R"]["BASE"]["REPLAY"](prior["prefix"])
    reference = initial[4]
    defenders = {initial[1]}
    closed = RULES["closed"](reference)
    for _ in range(4):
        defenders = {dest for b in defenders for dest in GRAPH["neighbors"](b, closed)}

    results = {}
    expected = {tuple(pair) for pair in prior["open_pairs"]}
    for pair, action, route in REPAIRS:
        assert pair in expected
        pivot, layout, next_defenders = first_action(pair, reference, defenders, action)
        bound = 2 + path_plan(pivot, layout, next_defenders, (None, route))
        results["/".join(pair)] = {"A_first": action, "B_after_pawn_reply": sorted(map(NAME, next_defenders)),
                                   "route": route, "bound_from_turn_54": bound}
    pair = ("Hc5", "Vb4")
    assert expected == {pair, *(row[0] for row in REPAIRS)}
    pivot, layout, next_defenders = first_action(pair, reference, defenders, "c4")
    remaining = {CELL("d3")}
    assert remaining <= next_defenders
    plans = {}
    for defender in sorted(next_defenders - remaining):
        plan = PROBE["finish"](pivot, layout, frozenset({defender}), 13)
        assert plan is not None, NAME(defender)
        plans[NAME(defender)] = {"plan": plan, "bound": 2 + path_plan(pivot, layout, {defender}, plan)}
    assert len(plans) == 16
    example = prior["prefix"] + ["Hc5", "d4", "f5", "d3", "e5", "c3", "d5",
                                 "c4", "d4", "c5", "Vb4", "c4", "d3"]
    state = PROBE["R"]["BASE"]["REPLAY"](example)
    assert len(example) == 56 and state == (pivot, CELL("d3"), 0, (3, 2), layout)
    results["/".join(pair)] = {"A_first": "c4", "plans_after_B_pawn_by_square": plans,
                               "uncovered_B_square": "d3", "remaining_history": example}
    report = {"prefix": prior["prefix"], "repairs": results, "fully_covered_pawn_reply_layouts": 3138}
    OUTPUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print("Verified 3,138 complete pawn-reply layouts. The fourth repair leaves only c4/d3.")


if __name__ == "__main__":
    main()

