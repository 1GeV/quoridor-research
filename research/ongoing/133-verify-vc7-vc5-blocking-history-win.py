"""Verify a full-rule win after the exact Stage 132 blocking history."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
PREVIOUS = run_path(str(HERE / "132-verify-vc7-d6-lower-fork.py"))
ROOF = run_path(str(HERE / "126-verify-seam-c6-complete.py"))
ACTIONS, REPLAY, CELL, RULES, NAME = (
    PREVIOUS[key] for key in ("ACTIONS", "REPLAY", "CELL", "RULES", "NAME"))
NO_WALL_FINISH = ROOF["CONTACT"]["no_wall_finish"]
BOUNDED_PAWN_WIN = ROOF["CONTACT"]["bounded_pawn_win"]
EAST_ROUTE = tuple(map(CELL, "d4 e4 e3 d3 c3".split()))
WEST_ROUTE = tuple(map(CELL, "c3 b3 b4 b5 b6 b7".split()))
OUT = HERE / "133-vc7-vc5-blocking-history-win-check.json"
COUNTS = Counter()
ARRIVALS = {}


def forward_actions(state, route):
    a, b, turn, reserves, layout = state
    assert turn == 0
    legal = set(RULES["movable"](a, b, RULES["closed"](layout)))
    index = route.index(a)
    for dest in reversed(route[index + 1:index + 3]):
        if dest in legal:
            yield dest, ROOF["defender_replies"](dest, b, reserves, layout)


def check_all(children, check):
    bound = 0
    for child in children.values():
        if not isinstance(child, tuple):
            return None
        leaf_bound = check(child)
        if leaf_bound is None:
            return None
        bound = max(bound, leaf_bound)
    return bound


@lru_cache(maxsize=8000)
def west(state):
    a, b, _, reserves, layout = state
    COUNTS["west"] += 1
    assert COUNTS["west"] <= 8000
    if a == WEST_ROUTE[-1]:
        return ROOF["roof"](state)
    if reserves[1] == 0:
        certificate = NO_WALL_FINISH(a, b, layout, 10)
        if certificate is not None:
            return certificate[0]
    for _, children in forward_actions(state, WEST_ROUTE):
        bound = check_all(children, west)
        if bound is not None:
            return 2 + bound
    if reserves[1] == 0 and BOUNDED_PAWN_WIN(a, b, 0, layout, 31):
        return 31
    return None


@lru_cache(maxsize=1500)
def east(state):
    a, b, _, reserves, layout = state
    COUNTS["east"] += 1
    assert COUNTS["east"] <= 1500
    if reserves[1] == 0:
        COUNTS["east_last_wall"] += 1
        return 31 if BOUNDED_PAWN_WIN(a, b, 0, layout, 31) else None
    if a == EAST_ROUTE[-1]:
        bound = west(state)
        assert bound is not None
        ARRIVALS[NAME(b)] = bound
        return bound
    for _, children in forward_actions(state, EAST_ROUTE):
        bound = check_all(children, east)
        if bound is not None:
            return 2 + bound
    return None


def main():
    assert not sys.flags.optimize
    previous = json.loads(PREVIOUS["OUT"].read_text(encoding="utf-8"))
    history = previous["exact_counterline"]
    state = REPLAY(history)
    assert len(history) == 54 and state[:4] == (CELL("d4"), CELL("c4"), 0, (3, 1))
    assert PREVIOUS["pawn_moves"](state) == {CELL("e4")}
    bound = east(state)
    assert bound is not None
    assert set(ARRIVALS) == {"c4", "d3", "e4", "e6", "f3", "f5", "g4"}
    first_replies = ACTIONS(ACTIONS(state)["e4"])
    assert len(first_replies) == 71
    assert len([reply for reply in first_replies if reply[0] in "HV"]) == 70
    result = {"history": history, "starting_move": "e4", "immediate_B_replies": len(first_replies),
              "checked_states": dict(COUNTS), "c3_arrivals_with_B_wall": ARRIVALS,
              "verified_bound": bound, "latest_goal_half_turn": len(history) + bound}
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if key != "history"}, indent=2))


if __name__ == "__main__":
    main()

