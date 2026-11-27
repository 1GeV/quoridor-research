"""Classify the final small far three-spend family at c5."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
FAR = run_path(str(HERE / "216-verify-d5-c5-i8-one-spend.py"))
ENGINE, REPLAY, CELL, load = (FAR[key] for key in ("ENGINE", "REPLAY", "CELL", "load"))
GRAPH = ENGINE["GRAPH"]
OUT = HERE / "230-d5-far-three-spend-exact-check.json"


def verify(saved=None):
    source = load("229-d5-far-shared-pair-routes-check.json")
    board = REPLAY(source["history"] + ["g5", "Vd3"])[4]
    a = CELL("c5")
    fixtures = {}
    for triple, squares in source["open"].items():
        layout = board
        for w in triple.split("/"):
            layout = GRAPH["add_wall"](layout, w)
        for square in squares:
            fixtures[triple + "/" + square] = (a, CELL(square), 0, (3, 1), layout)
    assert len(fixtures) == 465
    plans = {} if saved is None else saved["policies"]
    if saved is None:
        engine = ENGINE["Adaptive"](43, 720000, 47500)
        try:
            for key, state in fixtures.items():
                proof = engine.leaf(state)
                if proof is not None:
                    plans[key] = proof
            print("Short-route policies", len(plans), flush=True)
            for key in fixtures.keys() - plans.keys():
                proof = engine.cover(fixtures[key], 2, 8)
                if proof is not None:
                    plans[key] = proof
        except ENGINE["BudgetReached"]:
            pass
    counts = Counter()
    deadlines = {key: 54 + ENGINE["PREVIOUS"]["check"](fixtures[key], plan, counts)
                 for key, plan in sorted(plans.items())}
    return {"history": source["history"], "policies": plans, "deadlines": deadlines,
            "open": sorted(fixtures.keys() - plans.keys()), "counts": dict(counts)}


def main():
    assert sys.flags.optimize == 0
    record = sys.argv[1:] == ["--record"]
    assert record or not sys.argv[1:]
    saved = None if record else load(OUT.name)
    result = verify(saved)
    if record:
        OUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert saved == result
    print("Covered", len(result["policies"]), "latest", max(result["deadlines"].values(), default=None),
          "open", result["open"])


if __name__ == "__main__":
    main()
