"""Compose covered second-wall children at the three earlier wall replies."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
MODEL = run_path(str(HERE / "200-verify-ve3-pawn-first-one-spend.py"))
ACTIONS, REPLAY, CELL, NAME, RULES, load = (
    MODEL[key] for key in ("ACTIONS", "REPLAY", "CELL", "NAME", "RULES", "load")
)
OUT = HERE / "208-ve3-early-wall-composition-check.json"
B5, B6 = map(CELL, ("b5", "b6"))


def compose():
    source = load(MODEL["OUT"].name)
    transfers = load("205-ve3-one-spend-b6-transfers-check.json")
    second = load("206-ve3-second-wall-replies-check.json")
    c6 = load("207-ve3-ha7-c6-transfer-check.json")
    prior = load("198-ve3-two-entrance-finishes-check.json")
    assert source["history"] == transfers["history"] == second["history"] == c6["history"]
    root = REPLAY(source["history"])
    first_menu = ACTIONS(root)
    result = {}
    for wall in ("Ha7", "Vb5", "Vb6"):
        old = prior[wall]
        assert old["detour"]["complete"]
        normal = old["normal"]
        assert normal["spent"] and "last_wall_finish_by" in normal["live"]
        fixed = first_menu[wall][4]
        menus = {}
        one_spend = {}
        for first, old_first in source["arrival_data"].items():
            slot = old_first["direct_one_spend"][wall]
            for q in slot["arrivals"]:
                if q in slot["covered"]:
                    bound = slot["covered"][q]
                else:
                    key = first + "/" + wall + "/" + q
                    case = transfers["cases"][key]
                    assert case["b6_legal"] and not case["missing"]
                    bound = max(case["matched"].values())
                one_spend[q] = min(one_spend.get(q, bound), bound)

        sub = second["layouts"][wall]
        if wall == "Ha7":
            assert len(c6["branches"]) == sub["task_count"]
            assert all(type(value) is str for value in c6["branches"].values())
            wall_bounds = {key: max(75, sub["latest"], c6["stock_zero_deadline"],
                                     c6["Vb6_b3_Ha7_deadline"]) for key in c6["branches"]}
        else:
            if wall == "Vb6":
                assert sub["open"] == ["b3/Ha7"]
                assert c6["Vb6_b3_Ha7_deadline"]
            else:
                assert not sub["open"]
            wall_bounds = {key: sub["latest"] for key in sub["policies"]}
            if wall == "Vb6":
                wall_bounds["b3/Ha7"] = c6["Vb6_b3_Ha7_deadline"]
        counts = Counter()
        roots = {CELL(q) for q in one_spend}
        for q in sorted(roots):
            state = (B5, q, 0, (3, 2), fixed)
            after_b6 = ACTIONS(state)["b6"]
            menus[q] = {}
            for label, child in ACTIONS(after_b6).items():
                if label[0] in "HV":
                    key = NAME(q) + "/" + label
                    assert child[:4] == (B6, q, 0, (3, 1))
                    menus[q][label] = (child, wall_bounds[key])
        assert sum(len(values) for values in menus.values()) == sub["task_count"]

        zero_missing, one_missing = [], []
        upper = max(normal["spent"]["deadline"], normal["live"]["last_wall_finish_by"],
                    old["detour"]["deadline"])
        for q in normal["projection"]["0"]:
            if q in one_spend:
                counts["zero_extra_spend_roots"] += 1
                upper = max(upper, one_spend[q], *(t for _, t in menus[CELL(q)].values()))
            else:
                zero_missing.append(q)
        for (o, x, y), layout in RULES["wall_layouts"](fixed):
            added_wall = o + NAME((x, y))
            a_routes = RULES["goal_component"](layout, 9)
            b_routes = RULES["goal_component"](layout, 1)
            if B5 not in a_routes:
                continue
            closed = RULES["closed"](layout)
            for q in map(CELL, normal["projection"]["1"]):
                if q not in b_routes or q == B5:
                    continue
                counts["one_extra_spend_roots"] += 1
                assert B6 in RULES["movable"](B5, q, closed)
                for dest in RULES["movable"](q, B6, closed):
                    if dest not in menus or added_wall not in menus[dest]:
                        one_missing.append(added_wall + "/" + NAME(q) + "/" + NAME(dest))
                    else:
                        child, bound = menus[dest][added_wall]
                        assert child == (B6, dest, 0, (3, 1), layout)
                        counts["extra_wall_pawn_transfers"] += 1
                        upper = max(upper, bound)
        result[wall] = {"counts": dict(counts), "zero_missing": zero_missing,
                        "one_missing": sorted(one_missing),
                        "full_deadline": upper if not zero_missing and not one_missing else None}
    return {"history": source["history"], "cases": result}


def main():
    assert sys.flags.optimize == 0
    result = compose()
    if sys.argv[1:] == ["--record"]:
        OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    else:
        assert not sys.argv[1:] and load(OUT.name) == result
    print(result["cases"])


if __name__ == "__main__":
    main()
