"""Check selected full-rule continuations from the V(c,7) c4/c3 arrival."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
PRIOR = run_path(str(HERE / "141-verify-vc7-c6-c5-complete.py"))
LOCAL = PRIOR["PRIOR"]
ACTIONS, REPLAY, CELL = (PRIOR[key] for key in ("ACTIONS", "REPLAY", "CELL"))
OUTPUT = HERE / "142-vc7-c4-c3-continuations-check.json"
ACTIONS_AFTER_B = {
    "b3": "Va7", "d3": "Va7", "Ha7": "c5", "Ha8": "c5",
    "Hb8": "c5", "Hc4": "b4", "Vb7": "Va7",
}
REPAIR = {
    ("b3", "Hc4"): "b4", ("Ha7", "c4"): "c6", ("Hb8", "c4"): "Ha7",
    ("Hc4", "b3"): "Hb3", ("Hc4", "c4"): "Vb4",
}


def generate(root):
    policies = {}
    replies = ACTIONS(root)
    for first, action in ACTIONS_AFTER_B.items():
        children = {}
        for second, state in ACTIONS(ACTIONS(replies[first])[action]).items():
            assert isinstance(state, tuple)
            repair = REPAIR.get((first, second))
            if repair is None:
                plan = LOCAL["discover"](state, 2)
            else:
                after = ACTIONS(state)[repair]
                subtree = LOCAL["exchange"](after, 2)
                assert subtree is not None, (first, second, repair)
                plan = {"move": repair, "replies": subtree}
            assert plan is not None, (first, second)
            children[second] = plan
        policies[first] = {"move": action, "replies": children}
    return policies


def verify_previous(root, data, counts):
    child = ACTIONS(ACTIONS(root)["c5"])["c6"]
    assert child == REPLAY(data["history"])
    earlier = json.loads(LOCAL["OUTPUT"].read_text(encoding="utf-8"))
    assert earlier["history"] == data["history"]
    assert not earlier["plans"].keys() & data["plans"].keys()
    plans = earlier["plans"] | data["plans"]
    replies = ACTIONS(child)
    assert replies.keys() == plans.keys()
    latest = max(58 + LOCAL["check"](state, plans[action], counts)
                 for action, state in replies.items())
    assert latest == data["latest_A_win"]
    return latest


def main():
    assert sys.flags.optimize == 0
    previous = json.loads(PRIOR["OUTPUT"].read_text(encoding="utf-8"))
    history = previous["history"][:-2]
    root = REPLAY(history)
    assert len(history) == 55 and root[:4] == (CELL("c4"), CELL("c3"), 1, (3, 4))
    replies = ACTIONS(root)
    assert len(replies) == 84
    record = sys.argv[1:] == ["--generate"]
    if record:
        plans = generate(root)
    else:
        assert not sys.argv[1:]
        saved = json.loads(OUTPUT.read_text(encoding="utf-8"))
        plans = saved["plans"]
    assert {reply: plan["move"] for reply, plan in plans.items()} == ACTIONS_AFTER_B
    for (first, second), repair in REPAIR.items():
        assert plans[first]["replies"][second]["move"] == repair
    counts = Counter()
    deadlines = {reply: 56 + LOCAL["check"](replies[reply], plan, counts)
                 for reply, plan in plans.items()}
    new_counts = dict(counts)
    deadlines["c5"] = verify_previous(root, previous, counts)
    assert {reply for reply in replies if reply[0] not in "HV"} == {"b3", "c5", "d3"}
    result = {"history": history, "plans": plans, "all_legal_B_replies": len(replies),
              "per_reply_deadlines": deadlines, "new_certificate_counts": new_counts,
              "open_replies": sorted(replies.keys() - deadlines.keys())}
    if record:
        OUTPUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
        print("Discovery state visits", LOCAL["STOCK_REPORT"].total())
    else:
        assert saved == result
    print("Verified", len(deadlines), "of", len(replies), "replies.")
    print("Deadlines", deadlines, "New counts", new_counts)


if __name__ == "__main__":
    main()
