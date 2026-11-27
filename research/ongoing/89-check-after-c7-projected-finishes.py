"""Check short fixed finishes after A steps to c7 in a remaining b7 branch."""
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
PROJECTION = run_path(str(HERE / "88-verify-b7-short-fixed-repair.py"))
REF = PROJECTION["REF"]
ACTIONS = PROJECTION["ACTIONS"]
REPLAY = PROJECTION["REPLAY"]
CELL = PROJECTION["CELL"]
EDGE = PROJECTION["EDGE"]
NEIGHBORS = PROJECTION["NEIGHBORS"]
ROUTES = PROJECTION["routes"]
SQUARE = PROJECTION["square"]
WALL_CUTS = PROJECTION["wall_cuts"]


def verify_route(position, route):
    a, b, turn, _, layout = position
    assert route[0] == a and route[-1][1] == 9
    assert all(n in NEIGHBORS[p] for p, n in zip(route, route[1:]))
    base = REF["closed"](layout)
    if any(EDGE(p, n) in base for p, n in zip(route, route[1:])):
        return False
    defenders = {b}
    for i, (current, dest) in enumerate(zip(route, route[1:])):
        if turn == 1:
            if any(p == current or p in NEIGHBORS[current] for p in defenders):
                return False
            remaining = frozenset(EDGE(p, q) for p, q in zip(route[i:], route[i + 1:]))
            for _, after in WALL_CUTS(layout, remaining):
                if current in REF["goal_component"](after, 9):
                    if defenders & REF["goal_component"](after, 1):
                        return False
            defenders |= {q for p in defenders for q in NEIGHBORS[p] if EDGE(p, q) not in base}
        if dest in defenders or any(p[1] == 1 for p in defenders):
            return False
        turn = 1
    return True


def best_plan(state, half_turns):
    repairs = [(None, state)]
    repairs.extend((name, child) for name, child in ACTIONS(state).items() if name[0] in "HV")
    plans = []
    for repair, position in repairs:
        a, _, _, _, layout = position
        max_pawn_steps = (half_turns + 1) // 2 - int(repair is not None)
        for route in ROUTES(a, REF["closed"](layout), max_pawn_steps):
            if verify_route(position, route):
                bound = 2 * len(route) - 3 + (2 if repair is not None else 0)
                plans.append((bound, repair, list(map(SQUARE, route))))
    return min(plans, key=lambda p: p[0]) if plans else None


def main():
    assert not sys.flags.optimize
    inputs = json.loads((HERE / "89-b7-three-cases.json").read_text(encoding="utf-8-sig"))
    results = []
    for case in inputs:
        original = REPLAY(case["history"])
        after_c7 = ACTIONS(original)["c7"]
        defenses = ACTIONS(after_c7)
        plans, uncovered = {}, []
        for reply, child in defenses.items():
            assert isinstance(child, tuple)
            plan = best_plan(child, 9)
            if plan is None and reply == "Hb7" and case["name"].endswith("-Ha8"):
                route = list(map(CELL, ("c7", "b7", "a7", "a8", "b8", "c8", "c9")))
                repaired = ACTIONS(child)["Hb5"]
                assert verify_route(repaired, route)
                plan = (13, "Hb5", list(map(SQUARE, route)))
            if plan is None:
                uncovered.append(reply)
            else:
                plans[reply] = plan
        results.append({"case": case["name"], "history": case["history"],
                        "A_plays": "c7", "B_replies": len(defenses),
                        "plans": plans, "uncovered": uncovered})
        print(case["name"], len(plans), len(defenses), uncovered)
    assert all(not row["uncovered"] for row in results)
    assert [2 + max(plan[0] for plan in row["plans"].values()) for row in results] == [9, 9, 15]
    (HERE / "89-after-c7-projected-finishes.json").write_text(
        json.dumps(results, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
