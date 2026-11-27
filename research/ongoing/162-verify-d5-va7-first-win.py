"""Verify a full-rule d5 win after B plays V(a,7) on half-turn 42."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
PRIOR = run_path(str(HERE / "161-verify-d5-delayed-seam.py"))
EARLIER = PRIOR["PRIOR"]
CUT = EARLIER["PRIOR"]
GROUP = CUT["PRIOR"]
RULES, CELL, REPLAY, load, ACTIONS = (
    PRIOR[key] for key in ("RULES", "CELL", "REPLAY", "load", "ACTIONS")
)
PROBE = GROUP["PROBE"]
OUT = HERE / "162-d5-va7-first-win-check.json"
DIRECT = (None, "c5 b5 b6 b7 b8 b9")
C6_CUTS = {"Vb4", "Vb5"}


def fixed(state, plan):
    a, b, turn, stocks, board = state
    assert turn == 0 and stocks[0] >= int(bool(plan[0]))
    return GROUP["verify_route"](a, board, {b}, plan)


def find_plan(state):
    try:
        fixed(state, DIRECT)
    except AssertionError:
        a, b, _, _, board = state
        plan = PROBE["finish"](a, board, frozenset({b}), 10)
        assert plan is not None
        return plan
    return DIRECT


def main():
    assert sys.flags.optimize == 0
    transposition = load(EARLIER["OUTPUT"].name)
    delayed = load(PRIOR["OUTPUT"].name)
    assert transposition["history"] == delayed["prefix"]
    history = transposition["history"] + ["Va7"]
    start = REPLAY(history)
    assert len(history) == 42 and start[:4] == (CELL("d5"), CELL("f4"), 0, (4, 4))
    replies = ACTIONS(ACTIONS(start)["c5"])
    pawn_replies = transposition["pawn_reply_histories"]["Va7"]
    generate = sys.argv[1:] == ["--generate"]
    if not generate:
        assert not sys.argv[1:]
        saved = load(OUT.name)
    plans, bounds = {}, {}
    counts = Counter()
    for label, child in replies.items():
        assert isinstance(child, tuple)
        if label in pawn_replies:
            assert child == REPLAY(pawn_replies[label])
            bounds[label] = transposition["latest_finish"]
            counts["pawn_replies"] += 1
        elif label == "Vc4":
            bounds[label] = delayed["cases"]["Va7"]
            counts["delayed_seam"] += 1
        elif label in C6_CUTS:
            lower = ACTIONS(ACTIONS(child)["c6"])
            assert lower
            if generate:
                desc = {key: CUT["leaf"](state[0], state[4], {state[1]})
                        for key, state in lower.items()}
            else:
                desc = saved["plans"][label]
            assert desc.keys() == lower.keys()
            plans[label] = desc
            bounds[label] = 46 + max(GROUP["check_leaf"](state[0], state[4], {state[1]}, desc[key])
                                     for key, state in lower.items())
            counts["c6_replies"] += len(lower)
        else:
            plan = find_plan(child) if generate else saved["plans"][label]
            plans[label] = plan
            bounds[label] = 44 + fixed(child, plan)
            counts["direct_wall_replies"] += 1
    assert bounds.keys() == replies.keys()
    result = {"history": history, "plans": plans, "reply_count": len(replies),
              "deadlines": bounds, "counts": dict(counts), "deadline": max(bounds.values())}
    if generate:
        OUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert saved == json.loads(json.dumps(result))
    print("All", len(replies), "replies after c5 are covered. Deadline", result["deadline"])
    print("Verification counts", dict(counts))


if __name__ == "__main__":
    main()
