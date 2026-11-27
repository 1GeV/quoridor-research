"""Certify the c6 wall-reply children where Hc5 closes the retreat."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
FAR = run_path(str(HERE / "216-verify-d5-c5-i8-one-spend.py"))
ENGINE, REPLAY, CELL, RULES, load = (
    FAR[key] for key in ("ENGINE", "REPLAY", "CELL", "RULES", "load")
)
GRAPH = ENGINE["GRAPH"]
OUT = HERE / "239-d5-c6-blocked-retreat-repairs-check.json"


def verify(saved=None):
    data = load("238-d5-two-spend-wall-exits-check.json")
    reference = REPLAY(data["history"] + ["g5", "Vd3"])[4]
    tasks = {}
    for row in data["residual"]:
        action, square, *walls = row.split("/")
        if action != "c6":
            continue
        assert {"Vb4", "Hc5"} <= set(walls)
        board = reference
        for wall in walls:
            board = GRAPH["add_wall"](board, wall)
        a, b = CELL("c6"), CELL(square)
        assert a in RULES["goal_component"](board, 9) and b in RULES["goal_component"](board, 1)
        tasks[row] = (a, b, 0, (3, 1), board)
    assert len(tasks) == 148
    plans = {} if saved is None else saved["policies"]
    if saved is None:
        engine = ENGINE["Adaptive"](27, 485000, 29000)
        try:
            for key, state in sorted(tasks.items()):
                plan = engine.leaf(state)
                if plan is not None:
                    plans[key] = plan
            print("Single-route wins", len(plans), flush=True)
            for key in sorted(tasks.keys() - plans.keys()):
                plan = FAR["front_move"](tasks[key], "b6", engine)
                if plan is None:
                    plan = engine.cover(tasks[key], 2, 8)
                if plan is not None:
                    plans[key] = plan
        except ENGINE["BudgetReached"]:
            pass
    counts = Counter()
    bounds = {key: 56 + ENGINE["PREVIOUS"]["check"](tasks[key], plan, counts)
              for key, plan in sorted(plans.items())}
    return {"history": data["history"], "policies": plans, "deadlines": bounds,
            "open": sorted(tasks.keys() - plans.keys()), "counts": dict(counts)}


def main():
    assert sys.flags.optimize == 0
    record = sys.argv[1:] == ["--record"]
    assert record or not sys.argv[1:]
    saved = None if record else load(OUT.name)
    result = verify(saved)
    if record:
        OUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert result == saved
    print("Certified", len(result["policies"]), "latest", max(result["deadlines"].values(), default=None),
          "open", result["open"][:12], len(result["open"]))


if __name__ == "__main__":
    main()
