"""Replay both V(b,4) and V(b,5) branches and compose the exact c5 policy."""
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
BASE = run_path(str(HERE / "97-check-c6-guards.py"))
LOAD, REPLAY, ACTIONS, ROUTE, DISCOVER = (BASE[name] for name in
                                        ("LOAD", "REPLAY", "ACTIONS", "ROUTE", "DISCOVER"))
LIFT = run_path(str(HERE / "92-replay-b6-policies.py"))
CHECK_PLAN = LIFT["check_plan"]


def encode_plan(plan):
    bound, choice, outcome = plan
    if isinstance(outcome, dict):
        return [bound, choice, {reply: encode_plan(child) for reply, child in outcome.items()}]
    if isinstance(outcome, list):
        outcome = " ".join(outcome)
    return [bound, choice, outcome]


def verify_plan(state, plan):
    bound, choice, outcome = encode_plan(plan)
    if isinstance(outcome, str):
        assert ROUTE(state, outcome, choice) == (bound, choice, outcome)
        return bound
    assert choice is not None
    legal = ACTIONS(ACTIONS(state)[choice])
    assert legal and legal.keys() == outcome.keys()
    assert all(isinstance(child, tuple) for child in legal.values())
    assert bound == 2 + max(verify_plan(child, outcome[reply]) for reply, child in legal.items())
    return bound


def detour(state, choice):
    legal = ACTIONS(ACTIONS(state)[choice])
    plans = {}
    for reply, child in legal.items():
        assert isinstance(child, tuple)
        proof = DISCOVER(child, 8)
        assert proof is not None, (choice, reply)
        plans[reply] = encode_plan(proof)
    return [2 + max(plan[0] for plan in plans.values()), choice, plans]


def ha7_repair(state):
    legal = ACTIONS(ACTIONS(state)["Ha7"])
    plans = {}
    normal = ((None, "c6 c7 c8 c9"), ("Ha8", "c6 c7 c8 c9"),
              (None, "c6 c7 c8 b8 b9"), ("Hb8", "c6 c7 c8 b8 a8 a9"))
    for reply, child in legal.items():
        assert isinstance(child, tuple)
        candidates = ((None, "c6 c7 c8 b8 a8 a9"),) if reply == "Hb8" else normal
        proof = next((plan for wall, path in candidates if (plan := ROUTE(child, path, wall))), None)
        assert proof is not None, reply
        plans[reply] = encode_plan(proof)
    assert len(plans) == 84
    return [2 + max(plan[0] for plan in plans.values()), "Ha7", plans]


def main():
    assert not sys.flags.optimize
    transfer = LOAD("95-c5-b5-transfer-extra-check.json")
    stage95 = LOAD("95-c5-bypass-check.json")
    stage96 = LOAD("96-c5-preemptive-repair-check.json")
    stage97 = LOAD("97-c6-guard-check.json")
    root = REPLAY(stage96["history"])
    legal = ACTIONS(root)
    assert root[:4] == ((3, 5), (5, 4), 1, (4, 5))
    for record in stage97:
        key = record["incoming"]
        assert record["history"] == stage96["history"] + [key, "c6"]
        at_c6 = ACTIONS(legal[key])["c6"]
        replies = ACTIONS(at_c6)
        proof = record["covered"]
        if key == "Vb4":
            assert set(replies) - proof.keys() == {"Hb7", "Hc7", "Vb6"}
            proof["Hb7"] = detour(replies["Hb7"], "b6")
            proof["Hc7"] = detour(replies["Hc7"], "b6")
            proof["Vb6"] = ha7_repair(replies["Vb6"])
        assert replies.keys() == proof.keys()
        deadline = 2 + max(verify_plan(child, proof[reply]) for reply, child in replies.items())
        record["covered"] = proof
        record["uncovered"] = []
        record["bound_after_first_wall"] = deadline
        print(key, len(replies), deadline, flush=True)

    bounds = {key: data[1] if data[0] == "stage94" else data[0]
              for key, data in transfer["covered"].items()}
    bounds["Ha7"] = stage95["bound_after_Ha7"]
    bounds.update({wall: policy["bound_after_first_wall"] for wall, policy in stage96["new_policies"].items()})
    bounds.update({row["incoming"]: row["bound_after_first_wall"] for row in stage97})
    assert bounds.keys() == legal.keys() and len(bounds) == 95
    result = {"history": stage96["history"], "position": ["c5", "e4", "B"], "stocks": [4, 5],
              "B_replies": len(legal), "bound_from_B_turn": 1 + max(bounds.values()),
              "bounds_after_each_reply": bounds, "closing_policies": stage97}
    (HERE / "98-c5-complete-check.json").write_text(json.dumps(result, separators=(",", ":")) + "\n",
                                                  encoding="utf-8")
    print("c5 closed", len(legal), result["bound_from_B_turn"], flush=True)


if __name__ == "__main__":
    main()
