"""Verify the exact c6/c7 contact continuation using the full wall rules."""
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
PRIOR = run_path(str(HERE / "138-verify-vc7-west-c4-east-family.py"))
LEAVES = PRIOR["PREVIOUS"]["VERIFY"]
ACTIONS, REPLAY, CELL, RULES = (
    PRIOR[key] for key in ("ACTIONS", "REPLAY", "CELL", "RULES")
)
OUTPUT = HERE / "139-vc7-c8-contact-check.json"


def finish(state):
    return "A-wins" in ACTIONS(state)


def check_b8(state):
    replies = ACTIONS(ACTIONS(state)["b8"])
    assert len(replies) == 83
    repairs = {"Va8": ("Vb7", "b8 b7 a7 a8 a9")}
    bounds = {}
    for reply, child in replies.items():
        assert isinstance(child, tuple)
        plan = repairs.get(reply, (None, "b8 a8 a9"))
        bounds[reply] = LEAVES["verify_leaf"](child, plan)
    return 2 + max(bounds.values())


def check_c8(state):
    after_jump = ACTIONS(state)["c8"]
    assert isinstance(after_jump, tuple)
    replies = ACTIONS(after_jump)
    assert len(replies) == 87
    bounds = {}
    for reply, child in replies.items():
        assert isinstance(child, tuple)
        if reply == "Hb8":
            bounds[reply] = check_b8(child)
        else:
            assert finish(child), reply
            bounds[reply] = 1
    # Check the diagonal goal destinations when B occupies c9.
    a, b, _, _, board = replies["c9"]
    goals = sorted(PRIOR["NAME"](q) for q in RULES["movable"](a, b, RULES["closed"](board))
                   if q[1] == 9)
    assert goals == ["b9", "d9"]
    return 2 + max(bounds.values()), goals


def main():
    assert sys.flags.optimize == 0
    prefix = json.loads(PRIOR["OUTPUT"].read_text(encoding="utf-8"))["history_through_Vd5"]
    arrivals = PRIOR["two_pawn_reply_positions"](prefix)
    representatives = {}
    for arrival, history in arrivals.items():
        if arrival[0] != CELL("c4"):
            continue
        if "c5" not in ACTIONS(arrival):
            continue
        continuation = ["c5", "c6", "c7"]
        child = REPLAY(history + continuation)
        if child[:4] == (CELL("c6"), CELL("c7"), 0, (3, 4)):
            representatives[PRIOR["NAME"](arrival[1])] = history + continuation
    assert representatives.keys() == {"c3"}
    states = {REPLAY(history) for history in representatives.values()}
    assert len(states) == 1
    bound, diagonal = check_c8(states.pop())
    result = {"history": representatives["c3"], "start_half_turn": 58,
              "first_B_replies": 87, "B_replies_after_Hb8_b8": 83,
              "diagonal_goals_when_B_c9": diagonal,
              "A_bound": bound, "latest_A_win": 58 + bound}
    assert bound == 13
    if sys.argv[1:] == ["--record"]:
        OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    else:
        assert not sys.argv[1:]
        assert json.loads(OUTPUT.read_text(encoding="utf-8")) == result
    print("Verified the c6/c7 history,")
    print(
          "87 first replies and 83 after Hb8 b8, deadline", 58 + bound)


if __name__ == "__main__":
    main()
