"""Replay the three policy levels that cover every reply in both b7 positions."""
from pathlib import Path
from runpy import run_path
import json

HERE = Path(__file__).resolve().parent
BRANCH = run_path(str(HERE / "89-check-after-c7-projected-finishes.py"))
ACTIONS = BRANCH["ACTIONS"]
REPLAY = BRANCH["REPLAY"]
CELL = BRANCH["CELL"]
CHECK_ROUTE = BRANCH["verify_route"]

def load(filename):
    return json.loads((HERE / filename).read_text(encoding="utf-8-sig"))

def check_stored_plan(origin, plan):
    bound, first_wall, path = plan
    if first_wall is not None:
        assert first_wall[0] in "HV"
        state = ACTIONS(origin)[first_wall]
    else:
        state = origin
    assert bound == 2 * len(path) - 3 + (2 if first_wall else 0)
    assert CHECK_ROUTE(state, list(map(CELL, path)))

def verify_all():
    phase_86 = load("86-b7-policy-replay.json")["results"]
    phase_87 = load("87-b7-exact-five-ply-replay.json")
    phase_88 = load("88-b7-short-fixed-repair-replay.json")
    phase_89 = load("89-after-c7-projected-finishes.json")
    reports = []
    for entry in phase_86:
        history = entry["exact_history"]
        branch_wall = history[33]
        root = REPLAY(history)
        replies = ACTIONS(root)
        plans = dict.fromkeys(entry["covered_labels"], 5)
        assert set(plans) <= set(replies)
        for report in phase_87:
            if report["initial_branch"] == branch_wall and report["winning_repairs"]:
                wall = report["B_b7_reply"]
                assert wall not in plans and wall in replies
                plans[wall] = 5
        for report in phase_88:
            if report["history"][:-1] != history or not report["verified_policies"]:
                continue
            wall = report["history"][-1]
            assert wall not in plans
            policy = report["verified_policies"][0]
            check_stored_plan(replies[wall], (policy["win_bound"], policy["first_A_wall"], policy["route"]))
            plans[wall] = policy["win_bound"]
        for report in phase_89:
            if report["history"][:-1] != history:
                continue
            wall = report["history"][-1]
            assert wall not in plans
            children = ACTIONS(ACTIONS(replies[wall])["c7"])
            assert children.keys() == report["plans"].keys() and children
            for response, plan in report["plans"].items():
                check_stored_plan(children[response], plan)
            plans[wall] = 2 + max(plan[0] for plan in report["plans"].values())
        assert plans.keys() == replies.keys()
        assert 1 + max(plans.values()) == {"Vc7": 16, "Vc8": 10}[branch_wall]
        reports.append({"initial_branch": branch_wall, "history": history,
                        "wall_stocks": list(root[3]), "B_replies": len(replies),
                        "A_win_bound_from_B_turn": 1 + max(plans.values()),
                        "after_each_B_reply": plans})
    (HERE / "89-b7-full-frontier-check.json").write_text(json.dumps(reports, indent=2) + "\n", encoding="utf-8")
    for report in reports:
        print(report["initial_branch"], report["B_replies"], report["A_win_bound_from_B_turn"])

if __name__ == "__main__":
    verify_all()
