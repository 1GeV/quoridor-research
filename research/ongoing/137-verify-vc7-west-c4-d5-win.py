"""Check the c4/d5 west arrival and all its full-rule replies."""
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
LOWER = run_path(str(HERE / "132-verify-vc7-d6-lower-fork.py"))
ACTIONS, REPLAY, CELL, OUT = (LOWER[key] for key in ("ACTIONS", "REPLAY", "CELL", "OUT"))
VERIFY = run_path(str(HERE / "127-verify-vc7-b6-transfer.py"))
PROBE = LOWER["PROBE"]
OUTPUT = HERE / "137-vc7-west-c4-d5-win-check.json"
EXCEPTIONS = {"d4": "Va7", "Hb7": "b4"}


def leaf(state):
    a, b, side, _, layout = state
    assert side == 0
    plan = PROBE["finish"](a, layout, frozenset({b}), 9)
    assert plan is not None, state[:4]
    return [VERIFY["verify_leaf"](state, plan), *plan]


def build(root):
    plans = {}
    for reply, position in ACTIONS(root).items():
        assert isinstance(position, tuple)
        if reply in EXCEPTIONS:
            action = EXCEPTIONS[reply]
            children = {reply: leaf(child) for reply, child in ACTIONS(ACTIONS(position)[action]).items()}
            assert children
            plans[reply] = {"A_move": action, "plans": children,
                            "bound": 2 + max(plan[0] for plan in children.values())}
        else:
            plans[reply] = leaf(position)
    return plans


def replay(root, plans):
    replies = ACTIONS(root)
    assert replies.keys() == plans.keys() and len(replies) == 80
    assert {reply: plan["A_move"] for reply, plan in plans.items()
            if isinstance(plan, dict)} == EXCEPTIONS
    counts = {label: len(plans[label]["plans"]) for label in EXCEPTIONS}
    assert counts == {"d4": 78, "Hb7": 76}
    bound = 1 + max(VERIFY["verify_plan"](replies[reply], plan) for reply, plan in plans.items())
    return {"first_replies": len(replies), "second_reply_counts": counts,
            "bound_from_half_turn_55": bound, "latest_winning_half_turn": 55 + bound}


def main():
    assert not sys.flags.optimize
    source = json.loads(OUT.read_text(encoding="utf-8"))
    history = source["prefix_through_cut"] + ["Vd5", "c3", "d5", "d3", "d4", "d5", "c4"]
    root = REPLAY(history)
    assert len(history) == 55 and root[:4] == (CELL("c4"), CELL("d5"), 1, (3, 4))
    assert root[4] == REPLAY(source["prefix_through_cut"] + ["Vd5"])[4]
    if sys.argv[1:] == ["--generate"]:
        plans = build(root)
        summary = replay(root, plans)
        result = {"history": history, "summary": summary, "plans": plans}
        OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    else:
        assert not sys.argv[1:]
        result = json.loads(OUTPUT.read_text(encoding="utf-8"))
        assert result["history"] == history
        summary = replay(root, result["plans"])
        assert result["summary"] == summary
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()

