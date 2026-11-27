"""Build or replay the immediate wall continuations for the H(a,8) start."""
from collections import Counter
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
PROBE = run_path(str(HERE / "111-probe-seam-vb4.py"))
STAGE110 = PROBE["R"]
RULES, GRAPH, CELL = (PROBE[key] for key in ("F", "G", "CELL"))
C5 = CELL("c5")
OUTPUT = HERE / "123-seam-ha8-two-wall-win-check.json"


def check_plan(layout, defenders, plan):
    wall, route = plan
    return STAGE110["verify_grouped_route"](layout, defenders, wall, route)["bound"]


def preferred_plan(reply, early):
    if reply == "Hc5":
        wall, route = "Hb7", STAGE110["WEST_DETOUR"]
    else:
        wall, route = STAGE110["ROUTES_AFTER_HA8"].get(reply, ("Vb7", STAGE110["ORDINARY"]))
    return None if wall == early else wall, route


def cases(audit):
    reference = STAGE110["BASE"]["REPLAY"](audit["prefix"])
    board = reference[4]
    blocked = RULES["closed"](board)
    defenders = {reference[1]}
    for _ in range(4):
        defenders = {dest for b in defenders for dest in GRAPH["neighbors"](b, blocked)}
    assert len(defenders) == 15
    base = GRAPH["add_wall"](board, "Vb5")
    for row in audit["layout_audit"]:
        if row["first_A_start"] != "Ha8":
            continue
        other = next(wall for wall in row["walls"] if wall != "Vb5")
        before = GRAPH["add_wall"](base, other)
        possible = defenders & RULES["goal_component"](before, 1)
        assert possible and C5 in RULES["goal_component"](before, 9)
        guarded = STAGE110["wall_for_all"](before, possible, "Ha8")
        for reply, child, squares in STAGE110["grouped_replies"](guarded, possible):
            if reply != "pawn":
                yield other, reply, child, squares


def select_plan(other, reply, child, squares):
    preferred = preferred_plan(reply, other)
    try:
        check_plan(child, squares, preferred)
    except AssertionError:
        alternate = PROBE["finish"](C5, child, frozenset(squares), 12)
        assert alternate is not None, (other, reply)
        return alternate
    return preferred


def main():
    assert not sys.flags.optimize
    audit = json.loads((HERE / "113-seam-two-wall-pawn-transfer-check.json").read_text(encoding="utf-8"))
    generate = sys.argv[1:] == ["--generate"]
    if generate:
        data = {"prefix": audit["prefix"], "alternates": {}}
    else:
        assert not sys.argv[1:]
        data = json.loads(OUTPUT.read_text(encoding="utf-8"))
    assert data["prefix"] == audit["prefix"] == PROBE["PREFIX"]
    count = Counter()
    searched = set()
    bound = 0
    for other, reply, child, squares in cases(audit):
        key = f"{other}/{reply}"
        preferred = preferred_plan(reply, other)
        if generate:
            plan = select_plan(other, reply, child, squares)
            if plan != preferred:
                data["alternates"][key] = plan
        else:
            plan = data["alternates"].get(key, preferred)
        if key in data["alternates"]:
            searched.add(key)
        bound = max(bound, 2 + check_plan(child, squares, plan))
        count[other] += 1
    assert searched == data["alternates"].keys() and len(count) == 73
    summary = {"layouts": len(count), "immediate_wall_observations": sum(count.values()),
               "alternate_leaves": len(searched), "wall_branch_bound_from_turn_54": bound}
    if generate:
        data["summary"] = summary
        OUTPUT.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    else:
        assert summary == data["summary"]
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()

