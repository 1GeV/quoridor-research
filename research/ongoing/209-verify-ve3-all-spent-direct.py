"""Check direct b5 protection for every stock and the exhausted-stock finish."""
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
EXIT = run_path(str(HERE / "194-verify-ve3-b5-exit.py"))
ACTIONS, REPLAY, GRAPH, RULES, CELL, NAME, load = (
    EXIT[key] for key in ("ACTIONS", "REPLAY", "GRAPH", "RULES", "CELL", "NAME", "load")
)
OUT = HERE / "209-ve3-all-spent-direct-check.json"
B5, B6 = map(CELL, ("b5", "b6"))


def verify(saved=None):
    entry = load("197-ve3-he4-switch-check.json")
    history = entry["history"]
    root = REPLAY(history)
    board = root[4]
    path = GRAPH["path_cells"](entry["normal_route"])
    layer = {used: set() for used in range(4)}
    for reply in ("f4", "g3", "g5", "h4"):
        state = ACTIONS(root)[reply]
        assert state[:4] == (CELL("d5"), CELL(reply), 0, (3, 3))
        assert state[4] == board and entry["tested"][reply]["normal"]["half_turn"] == 59
        for used, squares in EXIT["envelopes"](board, path, state[1], budget=3).items():
            layer[used].update(squares)
    assert all(layer.values())
    closed = RULES["closed"](board)
    neighbors = GRAPH["neighbors"](B6, closed)
    assert B5 in neighbors
    cut_trials = {}
    for wall, layout in GRAPH["cut_trials"](board, GRAPH["path_edges"]((B5, B6))):
        a_stuck = B5 not in RULES["goal_component"](layout, 9)
        surviving = sorted(map(NAME, set.union(*layer.values()) & RULES["goal_component"](layout, 1)))
        cut_trials[wall] = {"destroys_A_route": a_stuck, "B_squares_retaining_route": surviving}
        assert a_stuck or not surviving
    contact = {str(used): sorted(map(NAME, squares & neighbors)) for used, squares in layer.items()}
    assert all(B6 not in squares for squares in layer.values())

    tree = {} if saved is None else saved["spent_tree"]
    deadline = None
    if saved is None or tree:
        try:
            deadline = 60 + EXIT["CORRIDOR"]["route_tree"](board, layer[3], 3, tree, saved is None, 3)
        except (RuntimeError, AssertionError) as error:
            assert saved is None
            print("Uniform spent-tree gap", str(error), flush=True)
            tree = {}
    return {"history": history, "layers": {str(k): sorted(map(NAME, v)) for k, v in layer.items()},
            "b5_b6_cut_tests": cut_trials, "b6_contact_before_next_B_turn": contact,
            "spent_tree": tree, "all_spent_deadline": deadline}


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
    print("Layers", {k: len(v) for k, v in result["layers"].items()})
    print("Cut tests", result["b5_b6_cut_tests"], "contact:", result["b6_contact_before_next_B_turn"])
    print("Spent-three deadline", result["all_spent_deadline"], "route nodes", len(result["spent_tree"]))


if __name__ == "__main__":
    main()
