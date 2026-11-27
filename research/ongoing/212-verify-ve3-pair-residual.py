"""Replay the residual one-wall policies on the legal two-wall envelope."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
FINISH = run_path(str(HERE / "195-verify-ve3-hf4-continuation.py"))
ACTIONS, REPLAY, GRAPH, RULES, CELL, load = (
    FINISH[k] for k in ("ACTIONS", "REPLAY", "GRAPH", "RULES", "CELL", "load")
)
LEAVES = FINISH["LEAVES"]
OUT = HERE / "212-ve3-pair-residual-check.json"


def verify(saved=None):
    source = load("211-ve3-pair-coverage-check.json")
    root = REPLAY(source["history"])
    fixtures = {}
    for pair, names in source["gaps"].items():
        first, second = pair.split("/")
        trial = GRAPH["add_wall"](GRAPH["add_wall"](root[4], first), second)
        for name in names:
            a, b = CELL("b6"), CELL(name)
            assert a in RULES["goal_component"](trial, 9)
            assert b in RULES["goal_component"](trial, 1)
            fixtures[pair + "/" + name] = (a, b, 0, (3, 1), trial)
    policies = {} if saved is None else saved["policies"]
    if saved is None:
        engine = LEAVES["Adaptive"](24, 350000, 27000)
        try:
            for key, fixture in sorted(fixtures.items()):
                proof = engine.cover(fixture, 2, 8)
                if proof:
                    policies[key] = proof
        except LEAVES["BudgetReached"]:
            pass
    assert policies.keys() <= fixtures.keys()
    counts = Counter()
    ranks = {key: LEAVES["PREVIOUS"]["check"](fixtures[key], plan, counts)
             for key, plan in sorted(policies.items())}
    return {"history": source["history"], "policies": policies, "ranks": ranks,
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
    print("Resolved", len(result["policies"]), "maximum rank",
          max(result["ranks"].values(), default=None), "open", result["open"])


if __name__ == "__main__":
    main()
