"""Check whether the c6 route covers the last two c5 wall replies."""
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
SOURCE = run_path(str(HERE / "93-check-b6-left-bypasses.py"))
LOAD, REPLAY, ACTIONS, DISCOVER = (SOURCE[k] for k in ("LOAD", "REPLAY", "ACTIONS", "candidate_plan"))
RULES = SOURCE["RULES"]
ROUTE = RULES["route_plan"]
APPLY = RULES["put_wall"]

GUARDS = ("Va7", "Vb8", "Ha8", "Hb7", "Hc7")
EARLY = (
    ("Va7", "c6 b6 b7 b8 b9"),
    ("Va7", "c6 c7 c8 c9"),
    ("Va7", "c6 c7 b7 b8 b9"),
    ("Ha8", "c6 c7 c8 c9"),
    ("Vb8", "c6 c7 c8 c9"),
    (None, "c6 c7 c8 c9"),
    (None, "c6 c7 b7 a7 a8 a9"),
    ("Hb7", "c6 c7 b7 a7 a8 a9"),
)


def add_template(templates, plan):
    choice = plan[1], " ".join(plan[2])
    if choice not in templates:
        templates.append(choice)
    return plan[0], *choice


def route_or_discover(state, templates):
    for wall, path in templates:
        plan = ROUTE(state, path, wall)
        if plan is not None:
            return plan
    proposal = DISCOVER(state, 8)
    if proposal is not None:
        return add_template(templates, proposal)
    return None


def check_guard(state, templates, guard):
    child = APPLY(state, guard)
    if child is None:
        return None
    result = {}
    for b_action, after in ACTIONS(child).items():
        if not isinstance(after, tuple):
            return None
        finish = route_or_discover(after, templates)
        if finish is None:
            return None
        result[b_action] = finish
    return 2 + max(plan[0] for plan in result.values()), guard, result


def main():
    assert not sys.flags.optimize
    history = LOAD("96-c5-preemptive-repair-check.json")["history"]
    root = REPLAY(history)
    reports = []
    for incoming in ("Vb4", "Vb5"):
        at_c6 = ACTIONS(ACTIONS(root)[incoming])["c6"]
        templates = list(EARLY)
        covered, missing = {}, []
        for first, state in ACTIONS(at_c6).items():
            if not isinstance(state, tuple):
                missing.append(first)
                continue
            result = route_or_discover(state, templates)
            if result is None:
                for guard in GUARDS:
                    result = check_guard(state, templates, guard)
                    if result is not None:
                        break
            if result is None:
                missing.append(first)
            else:
                covered[first] = result
        report = {"incoming": incoming, "history": history + [incoming, "c6"],
                  "covered": covered, "uncovered": missing}
        reports.append(report)
        print(incoming, len(covered), len(covered) + len(missing), missing, flush=True)
    (HERE / "97-c6-guard-check.json").write_text(json.dumps(reports, separators=(",", ":")) + "\n",
                                                 encoding="utf-8")


if __name__ == "__main__":
    main()
