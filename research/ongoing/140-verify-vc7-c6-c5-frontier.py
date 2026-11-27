"""Check explicit continuation certificates at the V(c,7) c6/c5 frontier."""
from collections import Counter
from functools import lru_cache
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
PRIOR = run_path(str(HERE / "139-verify-vc7-c8-contact.py"))
ACTIONS, REPLAY, CELL = (PRIOR[key] for key in ("ACTIONS", "REPLAY", "CELL"))
LEAVES, LOWER = PRIOR["LEAVES"], PRIOR["PRIOR"]
PROBE, NAME = LOWER["PROBE"], LOWER["NAME"]
OUTPUT = HERE / "140-vc7-c6-c5-frontier-check.json"
ROUTES = {
    "b6": ("b6 b7 b8 b9", "b6 b7 a7 a8 a9", "b6 c6 c7 c8 c9"),
    "c6": ("c6 c7 c8 c9", "c6 b6 b7 b8 b9", "c6 c7 b7 a7 a8 a9"),
    "b7": ("b7 b8 b9", "b7 a7 a8 a9", "b7 c7 c8 c9",
           "b7 b8 a8 a9", "b7 b8 c8 c9", "b7 a7 a8 b8 c8 c9"),
    "c7": ("c7 c8 c9", "c7 b7 b8 b9", "c7 b7 a7 a8 a9",
           "c7 c8 b8 a8 a9", "c7 b7 b8 a8 a9"),
    "b8": ("b8 a8 a9", "b8 b7 a7 a8 a9"),
    "c8": ("c8 b8 a8 a9", "c8 b8 b9", "c8 c7 b7 a7 a8 a9"),
}
GUARDS = (None, "Va7", "Ha8", "Vb7", "Hb7", "Hb8")
STOCK_REPORT = Counter()
CAP = 35000


def pawn_actions(state):
    a, b, turn, reserves, layout = state
    assert turn == 0
    moves = ACTIONS((a, b, turn, (0, 0), layout))
    return {label: (child if isinstance(child, str) else (*child[:3], reserves, layout))
            for label, child in moves.items()}


@lru_cache(maxsize=20000)
def route_leaf(state):
    a, b, _, _, layout = state
    for path in ROUTES.get(NAME(a), ()):
        for guard in GUARDS:
            plan = [guard, path]
            try:
                return [LEAVES["verify_leaf"](state, plan), *plan]
            except AssertionError:
                continue
    plan = PROBE["finish"](a, layout, frozenset({b}), 8)
    if plan:
        return [LEAVES["verify_leaf"](state, plan), *plan]
    return None


def exchange(after, depth):
    plans = {}
    replies = ACTIONS(after)
    assert replies
    for reply in sorted(replies, key=lambda action: (action[0] in "HV", action)):
        child = replies[reply]
        if isinstance(child, str) or (plan := discover(child, depth)) is None:
            return None
        plans[reply] = plan
    return plans


@lru_cache(maxsize=18000)
def discover(state, depth):
    STOCK_REPORT[state[3][1]] += 1
    assert STOCK_REPORT.total() <= CAP, "Discovery cap"
    moves = pawn_actions(state)
    if "A-wins" in moves:
        return "goal"
    if plan := route_leaf(state):
        return plan
    if depth:
        for dest in ("c8", "b8", "c7", "b7", "b6", "a7", "a8", "c6"):
            if dest not in moves:
                continue
            plans = exchange(moves[dest], depth - 1)
            if plans is not None:
                return {"move": dest, "replies": plans}
    return None


def check(state, plan, counts):
    assert isinstance(state, tuple) and state[2] == 0
    counts["A_certified_nodes"] += 1
    if plan == "contact":
        result, _ = PRIOR["check_c8"](state)
        return result
    if plan == "goal":
        assert "A-wins" in pawn_actions(state)
        return 1
    if isinstance(plan, list):
        bound, *route = plan
        assert LEAVES["verify_leaf"](state, route) == bound
        return bound
    after = ACTIONS(state)[plan["move"]]
    assert isinstance(after, tuple)
    replies = ACTIONS(after)
    assert replies.keys() == plan["replies"].keys() and replies
    counts["exact_B_replies_below_frontier"] += len(replies)
    return 2 + max(check(child, plan["replies"][reply], counts)
                   for reply, child in replies.items())


def proposed_plan(reply, state):
    if reply == "c7":
        return "contact"
    if reply in ("c4", "b5"):
        return [7, "Va7", "c6 c7 c8 c9"]
    if reply in ("Hb7", "Hb8", "Vb7"):
        return None
    after_c7 = pawn_actions(state)["c7"]
    policy = exchange(after_c7, 1)
    if policy is not None:
        return {"move": "c7", "replies": policy}
    return None


def main():
    assert sys.flags.optimize == 0
    stage139 = json.loads(PRIOR["OUTPUT"].read_text(encoding="utf-8"))
    history = stage139["history"][:-1]
    assert len(history) == 57 and history[-2:] == ["c5", "c6"]
    state = REPLAY(history)
    assert state[:4] == (CELL("c6"), CELL("c5"), 1, (3, 4))
    replies = ACTIONS(state)
    assert len(replies) == 85
    record = sys.argv[1:] == ["--generate"]
    if record:
        plans = {}
        for reply, child in replies.items():
            if plan := proposed_plan(reply, child):
                plans[reply] = plan
            else:
                print("Open within tested policy", reply, flush=True)
    else:
        assert not sys.argv[1:]
        saved = json.loads(OUTPUT.read_text(encoding="utf-8"))
        plans = saved["plans"]
    counts = Counter()
    bounds = {reply: 58 + check(replies[reply], plan, counts) for reply, plan in plans.items()}
    result = {"history": history, "all_legal_B_replies": len(replies), "plans": plans,
              "open_replies": sorted(replies.keys() - plans.keys()),
              "counts": dict(counts), "latest_A_win_by_reply": bounds}
    if record:
        OUTPUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
        print("Discovery state visits", STOCK_REPORT.total())
    else:
        assert saved == result
    print("Verified", len(plans), "of", len(replies), "replies through half-turn", max(bounds.values()),
          "Open:", result["open_replies"], "Counts:", dict(counts))


if __name__ == "__main__":
    main()
