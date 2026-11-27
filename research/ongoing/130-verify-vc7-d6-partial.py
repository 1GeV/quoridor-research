"""Replay a bounded menu of policies at the earlier V(c,7) d6 position."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
PRIOR = run_path(str(HERE / "129-verify-vc7-c6-complete.py"))
OLDER = PRIOR["PRIOR"]
ACTIONS, REPLAY, CELL = (PRIOR[k] for k in ("ACTIONS", "REPLAY", "CELL"))
D6 = CELL("d6")
OUTPUT = HERE / "130-vc7-d6-partial-check.json"
ACTIONS_AFTER_REPLY = ("Hb5", "Va7", "c6", "Vb8")
ALLOWED_SEARCH = 230
COMMON_PLANS = tuple(dict.fromkeys(
    [(None, "d6 " + route) for wall, route in PRIOR["C6_PLANS"] if wall is None]
    + [(wall, "d6 " + route) for wall, route in PRIOR["C6_PLANS"] if wall is not None]
    + [("Hb7", "d6 c6 c7 b7 a7 a8 b8 c8 c9")]
))


@lru_cache(maxsize=9000)
def leaf(state):
    if state[0] == D6:
        for plan in COMMON_PLANS:
            try:
                return [OLDER["verify_leaf"](state, plan), *plan]
            except AssertionError:
                continue
    return PRIOR["leaf"](state)


def build(root):
    checked, incomplete = {}, {}
    attempts = 0
    for first, child in ACTIONS(root).items():
        assert isinstance(child, tuple)
        if first == "b4":
            checked[first] = "Stage 129"
            continue
        choices = ACTIONS(child)
        missing = {}
        for move in ACTIONS_AFTER_REPLY:
            if move not in choices:
                continue
            if attempts == ALLOWED_SEARCH:
                missing[move] = "generation cap"
                break
            attempts += 1
            replies = ACTIONS(choices[move])
            plans = {}
            for reply, state in replies.items():
                proof = leaf(state) if isinstance(state, tuple) else None
                if proof is None:
                    missing[move] = reply
                    break
                plans[reply] = proof
            else:
                assert plans
                checked[first] = {"A_move": move, "plans": plans,
                                  "bound": 2 + max(plan[0] for plan in plans.values())}
                break
        else:
            incomplete[first] = missing
            continue
        if first not in checked:
            incomplete[first] = missing
    return checked, incomplete, attempts


def verify(root, history, prior, checked, incomplete):
    replies = ACTIONS(root)
    assert len(replies) == 93 and replies.keys() == checked.keys() | incomplete.keys()
    assert not checked.keys() & incomplete.keys()
    assert checked["b4"] == "Stage 129"
    bounds, moves = {}, Counter()
    exact_leaves = 0
    for reply, proof in checked.items():
        state = replies[reply]
        if proof == "Stage 129":
            assert reply == "b4" and history + [reply, "c6"] == prior["history"]
            assert ACTIONS(state)["c6"] == REPLAY(prior["history"])
            bound = 2 + prior["summary"]["bound_from_half_turn_49"]
            moves["c6 (Stage 129)"] += 1
        else:
            bound = 1 + OLDER["verify_plan"](state, proof)
            moves[proof["A_move"]] += 1
            exact_leaves += len(proof["plans"])
        bounds[reply] = bound
    return {"first_replies": len(replies), "covered": len(bounds),
            "first_moves": dict(moves), "route_leaves": exact_leaves,
            "bound_from_half_turn_47": max(bounds.values()), "unresolved": incomplete}


def main():
    assert not sys.flags.optimize
    prior = json.loads(PRIOR["OUT"].read_text(encoding="utf-8"))
    history = prior["history"][:-2]
    root = REPLAY(history)
    assert len(history) == 47 and root[:4] == (D6, CELL("c4"), 1, (4, 5))
    if sys.argv[1:] == ["--generate"]:
        checked, incomplete, attempts = build(root)
        summary = verify(root, history, prior, checked, incomplete)
        result = {"history": history, "summary": summary, "policies": checked, "attempts": attempts}
        OUTPUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert not sys.argv[1:]
        result = json.loads(OUTPUT.read_text(encoding="utf-8"))
        assert result["history"] == history
        summary = verify(root, history, prior, result["policies"], result["summary"]["unresolved"])
        assert summary == result["summary"]
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()

