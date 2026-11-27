"""Replay partial full-rule policies for the exceptional b6/b5 contact."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys
from time import perf_counter

HERE = Path(__file__).resolve().parent
CONTACT = run_path(str(HERE / "180-verify-d6-contact-exit-projection.py"))
CORRIDOR = CONTACT["CONTACT"]["CORRIDOR"]
LIB = run_path(str(HERE / "169-verify-d5-adaptive-residual.py"))
REPLAY, ACTIONS, RULES, CELL, load = (
    CORRIDOR[key] for key in ("REPLAY", "ACTIONS", "RULES", "CELL", "load")
)
RANK = CORRIDOR["TOOLS"]["RANK"]
OUTPUT = HERE / "183-d6-b6-b5-contact-check.json"
TARGETS = ("b4", "b7", "c5", "Va7", "Ha7", "Ha1", "Hb7", "Hb8", "Va1", "Vb6",
           "Ha8", "Vb7", "Vb8", "Va8", "Vb4", "Hc7", "Hc5")
A_CHOICES = ("b7", "b8", "c6", "c7", "c8", "a7", "a8", "b6", "c5", "Vb8",
             "Ha7", "Ha8", "Vb7", "Va7", "Hb8", "Hb7")


def discover(state, engine, depth):
    a, b, side, stocks, board = state
    assert side == 0
    if perf_counter() > engine.until:
        raise LIB["BudgetReached"]
    if any(q[1] == 9 for q in RULES["movable"](a, b, RULES["closed"](board))):
        return {"action": "A-wins"}
    if not stocks[1] and RANK(a, b, 0, board, 19):
        return {"pawn_rank": 19}
    if result := engine.leaf(state):
        return result
    if not depth:
        return None
    actions = LIB["fast_actions"](state)
    candidates = tuple(dict.fromkeys(A_CHOICES + tuple(k for k in actions if k[0] not in "HV")))
    for action in candidates:
        if action not in actions:
            continue
        replies = LIB["fast_actions"](actions[action])
        if "B-wins" in replies:
            continue
        plans = {}
        for reply in sorted(replies, key=lambda k: (k[0] in "HV", k)):
            child = discover(replies[reply], engine, depth - 1)
            if child is None:
                break
            plans[reply] = child
        else:
            return {"action": action, "replies": plans}
    return None


def check(state, policy, counts):
    a, b, side, stock, board = state
    assert side == 0
    if "pawn_rank" in policy:
        assert policy == {"pawn_rank": 19} and stock[1] == 0
        assert RANK(a, b, 0, board, 19)
        counts["pawn_only_leaves"] += 1
        return 19
    if "finish" in policy or policy == {"action": "A-wins"}:
        return LIB["PREVIOUS"]["check"](state, policy, counts)
    action = policy["action"]
    next_state = ACTIONS(state)[action]
    replies = ACTIONS(next_state)
    assert "B-wins" not in replies and replies.keys() == policy["replies"].keys()
    counts["exact_replies"] += len(replies)
    return 2 + max(check(child, policy["replies"][label], counts)
                   for label, child in replies.items())


def main():
    assert sys.flags.optimize == 0
    projection = load(CONTACT["OUT"].name)
    contact = load(CONTACT["CONTACT"]["OUT"].name)
    assert projection["history"] == contact["history"]
    history = contact["example_contact_history"] + ["b5", "b6"]
    state = REPLAY(history)
    assert len(history) == 57 and state[:4] == (CELL("b6"), CELL("b5"), 1, (3, 2))
    assert projection["at_b6_B_turn"] == {"4/0": ["b5"]}
    replies = ACTIONS(state)
    generate = len(sys.argv) > 1 and sys.argv[1] == "--generate"
    if generate:
        policies = load(OUTPUT.name)["policies"] if OUTPUT.exists() else {}
        until = perf_counter() + 65
        for reply in sys.argv[2:] or TARGETS:
            if reply in policies:
                continue
            remaining = min(until - perf_counter(), 7)
            if remaining <= 0:
                break
            engine = LIB["Adaptive"](remaining, 260000, 6000)
            try:
                plan = discover(replies[reply], engine, 3)
            except LIB["BudgetReached"]:
                plan = None
            if plan is not None:
                policies[reply] = plan
            print(reply, plan and plan.get("action", plan.get("finish")), flush=True)
    else:
        assert not sys.argv[1:]
        saved = load(OUTPUT.name)
        policies = saved["policies"]
    counts = Counter()
    deadlines = {reply: 58 + check(replies[reply], policy, counts)
                 for reply, policy in sorted(policies.items())}
    result = {"history": history, "policies": policies, "deadlines": deadlines,
              "B_reply_count": len(replies), "open": sorted(replies.keys() - policies.keys()),
              "checks": dict(counts)}
    if generate:
        OUTPUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert saved == result
    print("Full-rule contact replies verified", len(policies), "/", len(replies), dict(counts))


if __name__ == "__main__":
    main()
