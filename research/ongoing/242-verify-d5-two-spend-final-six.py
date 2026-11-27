"""Replay the six residual b5 children of the two-spend c5 arrival."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
FAR = run_path(str(HERE / "216-verify-d5-c5-i8-one-spend.py"))
ENGINE, REPLAY, CELL, load = (FAR[key] for key in ("ENGINE", "REPLAY", "CELL", "load"))
GRAPH = ENGINE["GRAPH"]
OUT = HERE / "242-d5-two-spend-final-six-check.json"


def verify(saved):
    source = load("241-d5-two-spend-special-core-routes-check.json")
    reference = REPLAY(source["history"] + ["g5", "Vd3"])[4]
    fixtures = {}
    for key in source["open"]:
        square, defender, *walls = key.split("/")
        assert square == "b5" and defender in ("h8", "i7")
        board = reference
        for wall in walls:
            board = GRAPH["add_wall"](board, wall)
        fixtures[key] = (CELL(square), CELL(defender), 0, (3, 1), board)
    assert len(fixtures) == 6
    policies = {} if saved is None else saved["policies"]
    if saved is None:
        engine = ENGINE["Adaptive"](25, 420000, 22000)
        try:
            for key, state in fixtures.items():
                proof = engine.cover(state, 2, 8)
                if proof:
                    policies[key] = proof
        except ENGINE["BudgetReached"]:
            pass
    counts = Counter()
    deadlines = {key: 56 + ENGINE["PREVIOUS"]["check"](fixtures[key], policy, counts)
                 for key, policy in sorted(policies.items())}
    return {"history": source["history"], "policies": policies, "deadlines": deadlines,
            "open": sorted(fixtures.keys() - policies.keys()), "counts": dict(counts)}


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
    print(result["deadlines"], "open", result["open"])


if __name__ == "__main__":
    main()
