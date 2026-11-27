"""Replay complete policies in the 18 two-spend pawn-transfer exceptions."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
FAR = run_path(str(HERE / "216-verify-d5-c5-i8-one-spend.py"))
ENGINE, REPLAY, CELL, load = (FAR[key] for key in ("ENGINE", "REPLAY", "CELL", "load"))
OUT = HERE / "220-d5-two-spend-exceptions-check.json"


def verify(saved=None):
    source = load("219-d5-two-spend-pawn-transfer-check.json")
    root = REPLAY(source["history"] + ["g5", "Vd3"])
    graph = ENGINE["GRAPH"]
    states = {}
    for key in source["open_pawn_starts"]:
        first, second, square = key.split("/")
        board = graph["add_wall"](graph["add_wall"](root[4], first), second)
        states[key] = (CELL("c5"), CELL(square), 0, (3, 2), board)
    assert len(states) == 18
    policies = {} if saved is None else saved["policies"]
    if saved is None:
        search = ENGINE["Adaptive"](32, 490000, 24000)
        try:
            for key, state in sorted(states.items()):
                proof = search.cover(state, 2, 8)
                if proof:
                    policies[key] = proof
        except ENGINE["BudgetReached"]:
            pass
    counts = Counter()
    deadlines = {key: 54 + ENGINE["PREVIOUS"]["check"](states[key], proof, counts)
                 for key, proof in sorted(policies.items())}
    return {"history": source["history"], "policies": policies,
            "deadlines": deadlines, "open": sorted(states.keys() - policies.keys()),
            "counts": dict(counts)}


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
    print("Certified", result["deadlines"], "open", result["open"])


if __name__ == "__main__":
    main()
