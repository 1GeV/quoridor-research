"""Verify the missing He4 detour arrival after the initial g5 reply."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
FINISH = run_path(str(HERE / "195-verify-ve3-hf4-continuation.py"))
ACTIONS, REPLAY, CELL, load = (FINISH[k] for k in ("ACTIONS", "REPLAY", "CELL", "load"))
ZERO, LEAVES = FINISH["ZERO"], FINISH["LEAVES"]
OUT = HERE / "201-ve3-he4-detour-b3-check.json"


def main():
    assert sys.flags.optimize == 0
    record = sys.argv[1:] == ["--record"]
    assert record or not sys.argv[1:]
    frontier = load("200-ve3-pawn-first-one-spend-check.json")
    assert frontier["arrival_data"]["g5"]["detour_only_He4"]["open"] == ["b3"]
    initial = REPLAY(frontier["history"])
    history = frontier["history"] + ["g5", "e5", "He4"]
    state = REPLAY(history)
    assert state[:4] == (CELL("e5"), CELL("g5"), 0, (3, 2))
    assert state[4] == ACTIONS(initial)["He4"][4]
    check = (CELL("b5"), CELL("b3"), 0, (3, 2), state[4])
    if record:
        discovery = LEAVES["Adaptive"](15, 200000, 13000)
        try:
            try:
                proof = ZERO["generate_policy"](check, discovery)
            except (AssertionError, KeyError):
                proof = discovery.cover(check, 3, 10, root=True)
        except LEAVES["BudgetReached"]:
            proof = None
    else:
        proof = load(OUT.name)["policy"]
    counts = Counter()
    result = {"history": history, "arrival": ["b5", "b3", "A", [3, 2], 64],
              "policy": proof, "deadline": None}
    if proof:
        result["deadline"] = 64 + LEAVES["PREVIOUS"]["check"](check, proof, counts)
    result["counts"] = dict(counts)
    if record:
        OUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert load(OUT.name) == result
    print("He4 detour b5/b3 deadline", result["deadline"], dict(counts), flush=True)


if __name__ == "__main__":
    main()
