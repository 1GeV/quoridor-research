"""Replay transferred b6 policies without selecting any alternative A moves."""
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
TOOLS = run_path(str(HERE / "91-retry-b6-contact-projection.py"))
ACTIONS = TOOLS["ACTIONS"]
CELL = TOOLS["CELL"]
REF = TOOLS["REF"]
REPLAY = TOOLS["REPLAY"]
CHECK_ROUTE = TOOLS["VERIFY_ROUTE"]
EDGES = TOOLS["FORK_EDGES"]


def check_plan(state, plan):
    assert isinstance(state, tuple) and state[2] == 0
    a, b, _, _, layout = state
    if len(plan) == 2:
        assert plan == [5, "b8-fork"] and a == CELL("b7") and 3 <= b[1] <= 6
        assert REF["parse_wall"]("Hd8") in layout and EDGES.isdisjoint(REF["closed"](layout))
        return 5
    bound, choice, suffix = plan
    if isinstance(suffix, str):
        actual = TOOLS["route_plan"](state, suffix, choice)
        assert actual is not None and list(actual) == plan
        return bound
    assert choice in ("c7", "c8")
    next_state = TOOLS["pawn"](state, CELL(choice))
    assert next_state is not None
    legal = ACTIONS(next_state)
    assert legal.keys() == suffix.keys()
    assert bound == 2 + max(check_plan(t, suffix[label]) for label, t in legal.items())
    return bound


def main():
    assert not sys.flags.optimize
    reports = json.loads((HERE / "92-b6-b7-policy-transfer-wall-pair-check.json").read_text(
        encoding="utf-8-sig"))
    out = []
    for report in reports:
        original = REPLAY(report["history"])
        assert original[:4] == (CELL("b6"), CELL("c4"), 1, (4, 5))
        choices = ACTIONS(original)
        covered, open_cases = report["covered"], report["unproved"]
        assert not (covered.keys() & open_cases.keys())
        assert choices.keys() == covered.keys() | open_cases.keys()
        deadlines = []
        for first, policy in covered.items():
            b7 = TOOLS["pawn"](choices[first], CELL("b7"))
            assert b7 is not None
            legal = ACTIONS(b7)
            subtree = policy["policy_after_A_b7"]
            assert legal.keys() == subtree.keys()
            bound = 2 + max(check_plan(t, subtree[label]) for label, t in legal.items())
            assert bound == policy["bound_from_after_B_reply"]
            deadlines.append(bound)
        summary = {
            "branch": report["branch"], "verified_first_replies": len(covered),
            "all_first_replies": len(choices), "max_bound_after_reply": max(deadlines),
            "unproved": open_cases if report["branch"] == "Vc8" else len(open_cases),
        }
        out.append(summary)
        print(summary, flush=True)
    (HERE / "92-b6-policy-independent-replay.json").write_text(
        json.dumps(out, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
