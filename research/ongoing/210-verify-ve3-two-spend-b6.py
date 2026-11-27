"""Check the b6 stock-transfer inclusions and the last-wall route tree."""
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
BASE = run_path(str(HERE / "209-verify-ve3-all-spent-direct.py"))
ACTIONS, REPLAY, GRAPH, RULES, CELL, NAME, load = (
    BASE[key] for key in ("ACTIONS", "REPLAY", "GRAPH", "RULES", "CELL", "NAME", "load")
)
OUT = HERE / "210-ve3-two-spend-b6-check.json"


def verify(saved=None):
    prior = load(BASE["OUT"].name)
    history = prior["history"]
    board = REPLAY(history)[4]
    layers = {int(key): set(map(CELL, row)) for key, row in prior["layers"].items()}
    b5, b6 = map(CELL, ("b5", "b6"))
    closed = RULES["closed"](board)
    neighbors = GRAPH["neighbors"](b6, closed)
    assert all(not squares & ({b5, b6} | neighbors) for squares in layers.values())
    tests = {}
    for spent in (1, 2):
        targets = {dest for q in layers[spent] for dest in GRAPH["neighbors"](q, closed)}
        tests[str(spent)] = {"targets": sorted(map(NAME, targets)),
                             "not_in_prior_layer": sorted(map(NAME, targets - layers[spent - 1]))}
    tree = {} if saved is None else saved["last_wall_tree"]
    deadline = None
    if saved is None or tree:
        try:
            deadline = 62 + BASE["EXIT"]["CORRIDOR"]["route_tree"](
                board, layers[2], 3, tree, saved is None, budget=3, pivot=b6, pawn_rank_cap=25)
        except (AssertionError, RuntimeError) as error:
            assert saved is None
            tree = {}
            print("Tree construction gap", str(error), flush=True)
    return {"history": history, "pawn_tests": tests, "last_wall_tree": tree,
            "last_wall_deadline": deadline}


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
    print("Pawn endpoint exceptions", {
        key: row["not_in_prior_layer"] for key, row in result["pawn_tests"].items()})
    print("Last-wall deadline", result["last_wall_deadline"], "nodes", len(result["last_wall_tree"]))


if __name__ == "__main__":
    main()
