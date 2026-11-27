"""Generate explicit five-ply defenses at the seven b7 fork exceptions."""
from collections import Counter
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
POLICY = run_path(str(HERE / "86-verify-b7-policy.py"))
RULES = POLICY["REF"]
ACTIONS = POLICY["actions"]
REPLAY = POLICY["replay"]
FINISHES = POLICY["finish_available"]
WALL = RULES["parse_wall"]
CELL = RULES["parse_cell"]
EDGE = RULES["rules"]["edge"]
EDGES = RULES["rules"]["EDGES"]
SLOTS = RULES["rules"]["SLOTS"]


def covers_three(state_after_wall):
    """Test the last three half-turns after B chooses a first reply."""
    a, b, side, stocks, layout = state_after_wall
    assert 3 <= b[1] <= 5 and side == 0 and 6 <= a[1] <= 8
    assert stocks[1] >= 1
    if FINISHES(state_after_wall):
        return None

    # After an A wall, or a pawn step without a direct finish, B can
    # move its pawn. From row <=5 even a jump cannot reach row 8.
    # With B below row 8 an A finish must be an ordinary step.
    # Check the remaining pawn steps that do threaten a direct finish.
    answers = {}
    only_pawns = a, b, side, (0, 0), layout
    for step, child in ACTIONS(only_pawns).items():
        assert isinstance(child, tuple)
        point = child[0]
        move_position = (*child[:3], stocks, layout)
        if not FINISHES((point, b, 0, stocks, layout)):
            continue
        assert point[1] == 8
        goal_edge = EDGE(point, (point[0], 9))
        legal_wall = next((reply for reply, checked in ACTIONS(move_position).items()
                           if reply[0] in "HV" and goal_edge in EDGES[WALL(reply)]
                           and not FINISHES(checked)), None)
        if legal_wall is None:
            return None
        answers[step] = legal_wall
    return answers


def certificate(position):
    covered, open_labels = {}, []
    for choice, child in ACTIONS(position).items():
        assert isinstance(child, tuple)
        for reply, after_reply in ACTIONS(child).items():
            if isinstance(after_reply, str) or (reply[0] in "HV" and int(reply[-1]) < 6):
                continue
            second_responses = covers_three(after_reply)
            if second_responses is not None:
                covered[choice] = {"first_B_reply": reply, "second_B_walls": second_responses}
                break
        else:
            open_labels.append(choice)
    return covered, open_labels


def main():
    assert not sys.flags.optimize
    inputs = json.loads((HERE / "86-roof-b7-exceptions-cases.json").read_text(encoding="utf-8-sig"))
    result = []
    for case in inputs:
        position = REPLAY(case["history"])
        a, b, side, stocks, _ = position
        assert (a, b, side, stocks) == (CELL("b7"), CELL("b4"), 0, (4, 4))
        covered, unproved = certificate(position)
        result.append({"case": case["name"], "history": case["history"],
                       "A_actions": len(covered) + len(unproved), "covered": covered,
                       "unproved": unproved})
        print(case["name"], len(covered), len(unproved), unproved[:8])
    recorder = HERE / "87-b7-five-ply-defense.json"
    recorder.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
