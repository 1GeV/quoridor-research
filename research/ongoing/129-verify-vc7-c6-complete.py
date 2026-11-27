"""Replay the two-turn frontier after c6 in the V(c,7) history."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
PRIOR = run_path(str(HERE / "127-verify-vc7-b6-transfer.py"))
ACTIONS, REPLAY, CELL = (PRIOR[k] for k in ("ACTIONS", "REPLAY", "CELL"))
VERIFY = PRIOR["verify_leaf"]
C6 = CELL("c6")
OUT = HERE / "129-vc7-c6-complete-check.json"
A_MOVES = ("Va7", "Hb5", "c7", "b6", "Ha8", "Vb8")
FIRST_PREFERENCE = {
    "Ha7": "c7", "Ha8": "c7", "Hb5": "b6", "Hb7": "Hb5",
    "Hb8": "c7", "Va7": "b6", "Va8": "c7", "Vb5": "c7",
}
C6_PLANS = (
    (None, "c6 b6 b7 b8 b9"),
    ("Va7", "c6 b6 b7 b8 b9"),
    (None, "c6 c7 c8 c9"),
    ("Ha8", "c6 c7 c8 c9"),
    ("Vb8", "c6 c7 c8 c9"),
    (None, "c6 c7 c8 b8 a8 a9"),
    (None, "c6 b6 b7 a7 a8 a9"),
    ("Hb8", "c6 b6 b7 a7 a8 a9"),
    ("Hb7", "c6 b6 b7 a7 a8 a9"),
    ("Hb7", "c6 b6 b7 a7 a8 b8 c8 c9"),
    (None, "c6 b6 b7 a7 a8 b8 c8 c9"),
    ("Ha8", "c6 b6 b7 a7 a8 b8 c8 c9"),
)


@lru_cache(maxsize=12000)
def leaf(state):
    if state[0] == C6:
        for plan in C6_PLANS:
            try:
                return [VERIFY(state, plan), *plan]
            except AssertionError:
                continue
    return PRIOR["find_leaf"](state)


def generate(root):
    proven, open_replies = {}, {}
    for label, state in ACTIONS(root).items():
        assert isinstance(state, tuple)
        choices = ACTIONS(state)
        preference = () if label not in FIRST_PREFERENCE else (FIRST_PREFERENCE[label],)
        misses = {}
        for move in dict.fromkeys((*preference, *A_MOVES)):
            if move not in choices:
                continue
            plans = {}
            for reply, child in ACTIONS(choices[move]).items():
                plan = leaf(child) if isinstance(child, tuple) else None
                if plan is None:
                    misses[move] = reply
                    break
                plans[reply] = plan
            else:
                assert plans
                proven[label] = {"A_move": move, "plans": plans,
                                 "bound": 2 + max(plan[0] for plan in plans.values())}
                break
        else:
            open_replies[label] = misses
    return proven, open_replies


def replay(root, old_root, proven, unresolved):
    legal = ACTIONS(root)
    assert len(legal) == 92 and legal.keys() == proven.keys() | unresolved.keys()
    assert not proven.keys() & unresolved.keys()
    assert ACTIONS(legal["c4"])["b6"] == old_root
    bounds, cases = [], 0
    for reply, policy in proven.items():
        bounds.append(1 + PRIOR["verify_plan"](legal[reply], policy))
        cases += len(policy["plans"])
    return {"root_replies": len(legal), "covered": len(proven), "leaf_count": cases,
            "starting_move_counts": dict(Counter(policy["A_move"] for policy in proven.values())),
            "bound_from_half_turn_49": max(bounds), "open_replies": unresolved}


def main():
    assert not sys.flags.optimize
    previous = json.loads(PRIOR["OUT"].read_text(encoding="utf-8"))
    assert previous["history"][-2:] == ["c4", "b6"]
    history = previous["history"][:-2]
    root, old_root = REPLAY(history), REPLAY(previous["history"])
    assert len(history) == 49 and root[:4] == (C6, CELL("b4"), 1, (4, 5))
    if sys.argv[1:] == ["--generate"]:
        proven, unresolved = generate(root)
        summary = replay(root, old_root, proven, unresolved)
        result = {"history": history, "summary": summary, "plans": proven}
        OUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert not sys.argv[1:]
        result = json.loads(OUT.read_text(encoding="utf-8"))
        assert result["history"] == history
        summary = replay(root, old_root, result["plans"], result["summary"]["open_replies"])
        assert result["summary"] == summary
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()

