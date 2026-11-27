"""Check the one-step-back V(c,7) predecessor using the b7 route and c7 pivot."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
PROBE = run_path(str(HERE / "111-probe-seam-vb4.py"))
GRAPH, RULES, CELL = (PROBE[key] for key in ("G", "F", "CELL"))
REPLAY, ACTIONS = (PROBE["R"]["BASE"][key] for key in ("REPLAY", "ACTIONS"))
C7, B7 = map(CELL, ("c7", "b7"))
B7_SHAFT = "b7 b8 b9"
B7_WEST = "b7 a7 a8 a9"
B7_DETOUR = "b7 a7 a8 b8 c8 c9"
C7_SHAFT = "c7 c8 c9"
C7_WEST = "c7 c8 b8 a8 a9"
B7_PLANS = (
    ("Va7", B7_SHAFT), (None, B7_SHAFT), ("Hb7", B7_WEST), ("Hb7", B7_DETOUR),
    ("Ha8", B7_DETOUR), (None, B7_WEST), (None, B7_DETOUR),
    (None, "b7 c7 c8 c9"), (None, "b7 b8 c8 c9"), (None, "b7 b8 a8 a9"),
    ("Vb8", "b7 c7 c8 c9"), ("Hb4", "b7 b6 c6 c7 c8 c9"), (None, "b7 c7 c8 b8 a8 a9"),
)
C7_PLANS = (
    (None, C7_SHAFT), ("Ha8", C7_SHAFT), (None, C7_WEST),
    ("Hb5", "c7 b7 a7 a8 b8 c8 c9"), (None, "c7 b7 b8 b9"),
    ("Hc5", "c7 b7 b8 c8 c9"), (None, "c7 c8 b8 b9"), ("Hb4", "c7 c8 b8 b9"),
)
OUT = HERE / "127-vc7-b6-transfer-check.json"


@lru_cache(maxsize=128)
def route_cells(route):
    return GRAPH["path_cells"](route)


def verify_leaf(state, plan):
    wall, route = plan
    a, defender, turn, stocks, layout = state
    path = route_cells(route)
    assert turn == 0 and path[0] == a
    defenders = {defender}
    if wall:
        assert stocks[0] > 0
        layout = PROBE["wall"](a, layout, defenders, wall)
        assert layout is not None
        if stocks[1]:
            GRAPH["check_cuts"](layout, GRAPH["path_edges"](path), a, defenders)
        defenders = GRAPH["project"](defenders, a, RULES["closed"](layout))
    GRAPH["verify_finish"](layout, path, defenders, b_has_walls=bool(stocks[1]))
    return 2 * len(path) - 3 + 2 * bool(wall)


@lru_cache(maxsize=12000)
def find_leaf(state):
    a, defender, _, _, layout = state
    for plan in C7_PLANS if a == C7 else B7_PLANS:
        try:
            return [verify_leaf(state, plan), *plan]
        except AssertionError:
            continue
    discovered = PROBE["finish"](a, layout, frozenset({defender}), 7)
    if discovered is not None:
        return [verify_leaf(state, discovered), *discovered]
    return None


def after_b7(state):
    leaf = find_leaf(state)
    if leaf is not None:
        return leaf
    next_turn = ACTIONS(state).get("c7")
    if not isinstance(next_turn, tuple):
        return None
    plans = {}
    for label, child in ACTIONS(next_turn).items():
        if not isinstance(child, tuple):
            return None
        plan = find_leaf(child)
        if plan is None:
            return None
        plans[label] = plan
    return {"A_move": "c7", "plans": plans, "bound": 2 + max(plan[0] for plan in plans.values())}


def verify_plan(state, plan):
    if isinstance(plan, list):
        bound, *leaf = plan
        assert bound == verify_leaf(state, leaf)
        return bound
    legal = ACTIONS(ACTIONS(state)[plan["A_move"]])
    assert legal.keys() == plan["plans"].keys()
    checked = 2 + max(verify_plan(child, plan["plans"][label]) for label, child in legal.items())
    assert checked == plan["bound"]
    return checked


def generate(root):
    results = {}
    incomplete = {}
    for first, after_first in ACTIONS(root).items():
        assert isinstance(after_first, tuple)
        middle = ACTIONS(after_first).get("b7")
        if not isinstance(middle, tuple):
            incomplete[first] = "b7 unavailable"
            continue
        plans = {}
        for second, after_second in ACTIONS(middle).items():
            assert isinstance(after_second, tuple)
            plan = after_b7(after_second)
            if plan is None:
                incomplete[first] = second
                break
            plans[second] = plan
        else:
            results[first] = plans
    return results, incomplete


def main():
    assert not sys.flags.optimize
    stage90 = json.loads((HERE / "90-b6-b7-policy-transfer-check.json").read_text(encoding="utf-8-sig"))
    branch = next(entry for entry in stage90 if entry["branch"] == "Vc7")
    history = branch["history"]
    root = REPLAY(history)
    assert len(history) == 51 and root[:4] == (CELL("b6"), CELL("c4"), 1, (4, 5))
    generate_data = sys.argv[1:] == ["--generate"]
    if generate_data:
        plans, incomplete = generate(root)
    else:
        assert not sys.argv[1:]
        saved = json.loads(OUT.read_text(encoding="utf-8"))
        assert saved["history"] == history
        plans, incomplete = saved["plans"], saved["first_uncovered_replies"]
    replies = ACTIONS(root)
    assert len(replies) == 93 and replies.keys() == plans.keys() | incomplete.keys()
    assert not plans.keys() & incomplete.keys()
    bounds = {}
    for first, policy in plans.items():
        branches = ACTIONS(ACTIONS(replies[first])["b7"])
        assert branches.keys() == policy.keys()
        bounds[first] = 3 + max(verify_plan(child, policy[second]) for second, child in branches.items())
    summary = {"initial_B_replies": len(replies), "fully_covered": len(plans),
               "bound_from_half_turn_51": max(bounds.values()),
               "remaining_by_failure": Counter(incomplete.values())}
    if generate_data:
        data = {"history": history, "summary": summary, "plans": plans,
                "first_uncovered_replies": incomplete}
        OUT.write_text(json.dumps(data, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert summary == saved["summary"]
    print(json.dumps(summary, indent=2))
    print("Open replies:", incomplete)


if __name__ == "__main__":
    main()

