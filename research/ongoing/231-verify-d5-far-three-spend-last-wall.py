"""Verify last-wall continuations after three possible approaches from c5."""
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
BASE = run_path(str(HERE / "176-verify-d6-hc3-b5-corridor.py"))
GRAPH, RULES, CELL, REPLAY, load = (BASE[key] for key in ("GRAPH", "RULES", "CELL", "REPLAY", "load"))
OUT = HERE / "231-d5-far-three-spend-last-wall-check.json"
PIVOTS = ("b5", "c4", "c6")


def verify(saved=None, earlier=None):
    if earlier is None:
        earlier = load("222-d5-far-two-guard-completion-check.json")
    history = earlier["history"]
    reference = REPLAY(history + ["g5", "Vd3"])[4]
    defenders = set(map(CELL, earlier["defender_layers"][0]))
    result = {}
    for label in PIVOTS:
        tree = {} if saved is None else saved["pivots"][label]["tree"]
        deadline = None
        if saved is None or tree:
            try:
                deadline = 56 + BASE["route_tree"](reference, defenders, 4, tree, saved is None,
                                                  budget=4, pivot=CELL(label), pawn_rank_cap=27)
            except (AssertionError, RuntimeError) as error:
                assert saved is None
                print("Last-wall tree gap", label, error, flush=True)
                tree = {}
        result[label] = {"tree": tree, "deadline": deadline}
    return {"history": history, "pivots": result}


def main():
    assert sys.flags.optimize == 0
    record = sys.argv[1:] == ["--record"]
    assert record or not sys.argv[1:]
    old = None if record else load(OUT.name)
    result = verify(old)
    if record:
        OUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert old == result
    print({pivot: (info["deadline"], len(info["tree"])) for pivot, info in result["pivots"].items()})


if __name__ == "__main__":
    main()
