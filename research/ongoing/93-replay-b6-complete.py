"""Replay the two remaining replies at the V(c,8) b6 position."""
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
LIFT = run_path(str(HERE / "92-replay-b6-policies.py"))
TOOLS = LIFT["TOOLS"]
ACTIONS = LIFT["ACTIONS"]
CELL = LIFT["CELL"]
REPLAY = LIFT["REPLAY"]
CHECK_PLAN = LIFT["check_plan"]


def read(name):
    return json.loads((HERE / name).read_text(encoding="utf-8-sig"))


def main():
    assert not sys.flags.optimize
    old_summary = read("92-b6-policy-independent-replay.json")
    transfer = read("92-b6-b7-policy-transfer-wall-pair-check.json")[1]
    assert transfer["branch"] == "Vc8"
    assert old_summary[1]["verified_first_replies"] == len(transfer["covered"]) == 93
    history = transfer["history"]
    root = REPLAY(history)
    first = ACTIONS(root)
    assert set(first) - transfer["covered"].keys() == {"Ha7", "Vb6"}

    western_repair = TOOLS["route_plan"](first["Vb6"], "b6 b7 b8 b9", "Va7")
    assert western_repair == (7, "Va7", "b6 b7 b8 b9")

    bypass = read("93-b6-left-bypasses.json")[0]
    assert bypass["history"] == history + ["Ha7", "c6"]
    after_c6 = ACTIONS(first["Ha7"])["c6"]
    replies = ACTIONS(after_c6)
    policies = bypass["verified_plans"]
    assert set(replies) - policies.keys() == {"c5"}
    checked = {label: CHECK_PLAN(replies[label], [bound, wall, " ".join(route)])
               for label, (bound, wall, route) in policies.items()}

    continuation = transfer["covered"]["c5"]["policy_after_A_b7"]["Ha7"]
    assert continuation[1] == "c7"
    coming_from_c6 = ACTIONS(replies["c5"])["c7"]
    coming_from_b7 = REPLAY(history + ["c5", "b7", "Ha7", "c7"])
    assert coming_from_c6 == coming_from_b7
    checked["c5"] = CHECK_PLAN(REPLAY(history + ["c5", "b7", "Ha7"]), continuation)

    new_bounds = {"Ha7": 2 + max(checked.values()), "Vb6": western_repair[0]}
    complete = {"history": history, "A": "b6", "B": "c4", "to_move": "B",
                "stocks": [4, 5], "verified_B_replies": len(first),
                "HA7_continuations": len(checked), "new_deadlines_after_reply": new_bounds,
                "win_bound_from_B_turn": 1 + max(old_summary[1]["max_bound_after_reply"],
                                                 *new_bounds.values())}
    assert complete["verified_B_replies"] == 95
    assert complete["win_bound_from_B_turn"] == 16
    (HERE / "93-b6-complete-check.json").write_text(json.dumps(complete, indent=2) + "\n",
                                                     encoding="utf-8")
    print(complete)


if __name__ == "__main__":
    main()
