"""Probe the two b6 bypasses using one wall and an ordinary route."""
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
RULES = run_path(str(HERE / "91-retry-b6-contact-projection.py"))
LOAD = RULES["load"]
REPLAY = RULES["REPLAY"]
ACTIONS = RULES["ACTIONS"]
ROUTES = RULES["ROOF"]["ROUTES"]
CLOSED = RULES["REF"]["closed"]
WALL_PLAY = RULES["put_wall"]
CHECK = RULES["VERIFY_ROUTE"]
NAME = RULES["ROOF"]["SQUARE"]


def candidate_plan(state, max_steps=7):
    wall_candidates = [None]
    wall_candidates.extend((
        "Ha7", "Ha8", "Hb4", "Hb5", "Hb7", "Hb8", "Hc5", "Hc7",
        "Va7", "Va8", "Vb3", "Vb4", "Vb5", "Vb6", "Vb7", "Vb8",
    ))
    for chosen_wall in wall_candidates:
        position = WALL_PLAY(state, chosen_wall) if chosen_wall else state
        if position is None:
            continue
        a, _, _, _, layout = position
        paths = sorted(ROUTES(a, CLOSED(layout), max_steps - bool(chosen_wall)), key=len)
        for path in paths:
            if CHECK(position, path):
                return [2 * len(path) - 3 + 2 * bool(chosen_wall), chosen_wall, list(map(NAME, path))]
    return None


def main():
    assert not sys.flags.optimize
    record = LOAD("92-b6-b7-policy-transfer-wall-pair-check.json")[1]
    result = []
    for first_wall, bypass in (("Ha7", "c6"), ("Vb6", "b5")):
        history = record["history"] + [first_wall, bypass]
        before_reply = REPLAY(history)
        replies = ACTIONS(before_reply)
        proved, open_branches = {}, []
        for label, branch in replies.items():
            assert isinstance(branch, tuple)
            plan = candidate_plan(branch)
            if plan is None:
                open_branches.append(label)
            else:
                proved[label] = plan
        report = {"history": history, "bypass": bypass, "B_legal_replies": len(replies),
                  "verified_plans": proved, "unproved": open_branches}
        result.append(report)
        print(first_wall, bypass, len(proved), len(replies), open_branches[:30], flush=True)
    (HERE / "93-b6-left-bypasses.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
