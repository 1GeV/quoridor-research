"""Verify the final four replies at the V(c,7) c6/c5 frontier."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
PRIOR = run_path(str(HERE / "140-verify-vc7-c6-c5-frontier.py"))
ACTIONS, REPLAY, CELL = (PRIOR[key] for key in ("ACTIONS", "REPLAY", "CELL"))
OUTPUT = HERE / "141-vc7-c6-c5-complete-check.json"
FIRST_ACTIONS = {"Hb7": "b6", "Hb8": "Ha7", "Vb6": "Va7", "Vb7": "Va7"}
DEEPER_REPLIES = {
    "Hb7": {"b5": 3, "c6": 3},
    "Hb8": {"c7": 2},
    "Vb6": {"c7": 1},
    "Vb7": {"c7": 1},
}


def generate(replies):
    plans = {}
    for first_reply, a_action in FIRST_ACTIONS.items():
        next_replies = ACTIONS(ACTIONS(replies[first_reply])[a_action])
        children = {}
        for reply, child in next_replies.items():
            assert isinstance(child, tuple)
            depth = DEEPER_REPLIES[first_reply].get(reply, 0)
            plan = PRIOR["discover"](child, depth)
            assert plan is not None, (first_reply, a_action, reply)
            children[reply] = plan
        plans[first_reply] = {"move": a_action, "replies": children}
    return plans


def main():
    assert sys.flags.optimize == 0
    previous = json.loads(PRIOR["OUTPUT"].read_text(encoding="utf-8"))
    stage139 = PRIOR["PRIOR"]
    contact = json.loads(stage139["OUTPUT"].read_text(encoding="utf-8"))
    history = contact["history"][:-1]
    assert len(history) == 57 and previous["history"] == history
    root = REPLAY(history)
    assert root[:4] == (CELL("c6"), CELL("c5"), 1, (3, 4))
    replies = ACTIONS(root)
    assert len(replies) == 85
    record = sys.argv[1:] == ["--generate"]
    if record:
        plans = generate(replies)
    else:
        assert not sys.argv[1:]
        saved = json.loads(OUTPUT.read_text(encoding="utf-8"))
        plans = saved["plans"]

    assert {reply: plan["move"] for reply, plan in plans.items()} == FIRST_ACTIONS
    assert plans.keys() == set(previous["open_replies"])
    assert not plans.keys() & previous["plans"].keys()
    all_plans = previous["plans"] | plans
    assert all_plans.keys() == replies.keys()
    counts = Counter()
    bounds = {reply: 58 + PRIOR["check"](replies[reply], plan, counts)
              for reply, plan in all_plans.items()}
    assert {reply: bounds[reply] for reply in previous["plans"]} == previous["latest_A_win_by_reply"]
    result = {"history": history, "plans": plans, "all_legal_B_replies": len(replies),
              "new_B_replies": {reply: len(plan["replies"]) for reply, plan in plans.items()},
              "new_finish_deadlines": {reply: bounds[reply] for reply in plans},
              "counts_in_combined_replay": dict(counts), "latest_A_win": max(bounds.values())}
    if record:
        OUTPUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
        print("Discovery state visits", PRIOR["STOCK_REPORT"].total())
    else:
        assert saved == result
    print("Verified all", len(replies), "legal B replies.")
    print("New deadlines", result["new_finish_deadlines"],
          "overall deadline", result["latest_A_win"], "counts", dict(counts))


if __name__ == "__main__":
    main()
