"""Verify six replies left at the V(c,7) d6 predecessor."""
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
PRIOR = run_path(str(HERE / "130-verify-vc7-d6-partial.py"))
ACTIONS, REPLAY = (PRIOR[key] for key in ("ACTIONS", "REPLAY"))
OUTPUT = HERE / "131-vc7-d6-six-repairs-check.json"
CHOICES = {
    "d4": ("Hb5", {"d5": "Hd5"}),
    "c5": ("Hb5", {"d5": "Hd5"}),
    "Hb8": ("Hb5", {"Vb6": "c6"}),
    "Va8": ("Hb5", {"Vb6": "c6"}),
    "Vb5": ("c6", {"c5": "Hc5"}),
    "Vb6": ("Hb5", {"Hb8": "c6", "Va8": "c6"}),
}


def exchange(position, move, exceptions=None):
    child = ACTIONS(position)[move]
    assert isinstance(child, tuple)
    replies = ACTIONS(child)
    exceptions = exceptions or {}
    assert exceptions.keys() <= replies.keys()
    plans = {}
    for response, state in replies.items():
        assert isinstance(state, tuple)
        if response in exceptions:
            plan = exchange(state, exceptions[response])
        else:
            plan = PRIOR["leaf"](state)
        assert plan is not None, (move, response)
        plans[response] = plan
    bound = 2 + max(plan[0] if isinstance(plan, list) else plan["bound"] for plan in plans.values())
    return {"A_move": move, "plans": plans, "bound": bound}


def replay(root, stored):
    replies = ACTIONS(root)
    assert stored.keys() == CHOICES.keys()
    bounds, leaves = {}, 0
    for first, proof in stored.items():
        move, exceptions = CHOICES[first]
        assert proof["A_move"] == move
        checked_exceptions = {reply: child["A_move"] for reply, child in proof["plans"].items()
                              if isinstance(child, dict)}
        assert checked_exceptions == exceptions
        bounds[first] = 1 + PRIOR["OLDER"]["verify_plan"](replies[first], proof)
        leaves += sum(len(child["plans"]) if isinstance(child, dict) else 1
                      for child in proof["plans"].values())
    return bounds, leaves


def main():
    assert not sys.flags.optimize
    before = json.loads(PRIOR["OUTPUT"].read_text(encoding="utf-8"))
    history = before["history"]
    root = REPLAY(history)
    assert before["summary"]["unresolved"].keys() == CHOICES.keys() | {"Vc5"}
    assert len(history) == 47 and len(ACTIONS(root)) == 93
    generate = sys.argv[1:] == ["--generate"]
    if generate:
        legal = ACTIONS(root)
        proofs = {first: exchange(legal[first], *actions) for first, actions in CHOICES.items()}
    else:
        assert not sys.argv[1:]
        saved = json.loads(OUTPUT.read_text(encoding="utf-8"))
        assert saved["history"] == history
        proofs = saved["policies"]
    bounds, leaves = replay(root, proofs)
    histories = {f"{first}/{later}": history + [first, move, later, repair]
                 for first, (move, extra) in CHOICES.items() for later, repair in extra.items()}
    assert {len(path) for path in histories.values()} == {51}
    assert REPLAY(histories["d4/d5"]) == REPLAY(histories["c5/d5"])
    assert REPLAY(histories["Hb8/Vb6"]) == REPLAY(histories["Vb6/Hb8"])
    assert REPLAY(histories["Va8/Vb6"]) == REPLAY(histories["Vb6/Va8"])
    covered = before["summary"]["covered"] + len(proofs)
    assert covered == 92
    report = {"history": history, "policies": proofs, "new_replies": len(proofs),
              "bound_from_half_turn_47": max(before["summary"]["bound_from_half_turn_47"], *bounds.values()),
              "bounds_by_reply": bounds, "route_leaves": leaves, "covered": covered,
              "continuation_histories": histories, "unresolved": ["Vc5"]}
    if generate:
        OUTPUT.write_text(json.dumps(report, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert report == saved
    print("Verified", covered, "of 93 replies. New route leaves", leaves,
          "deadline", 47 + report["bound_from_half_turn_47"], "open Vc5.")


if __name__ == "__main__":
    main()

