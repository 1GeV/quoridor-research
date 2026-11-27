"""Check the b5 exits after five protected entrances at the Ve3 predecessor."""
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
FRONTIER = run_path(str(HERE / "193-verify-ve3-route-entrance.py"))
CORRIDOR = run_path(str(HERE / "176-verify-d6-hc3-b5-corridor.py"))
GRAPH, RULES, ACTIONS, REPLAY, CELL, NAME, load = (
    FRONTIER[key] for key in ("GRAPH", "RULES", "ACTIONS", "REPLAY", "CELL", "NAME", "load")
)
OUT = HERE / "194-ve3-b5-exit-check.json"
PIVOT = CELL("b5")


def envelopes(board, path, b, budget=2):
    closed = RULES["closed"](board)
    layer = {0: {b}}
    for point in path[1:]:
        following = {}
        near = GRAPH["neighbors"](point, closed)
        for spent, squares in layer.items():
            advance = following.setdefault(spent, set())
            for q in squares:
                assert q != point
                advance.update(GRAPH["neighbors"](q, closed) - {point})
                if q in near:
                    advance.update(near - {q})
            if spent < budget:
                following.setdefault(spent + 1, set()).update(squares)
        assert all(q[1] != 1 for squares in following.values() for q in squares)
        layer = following
    assert all(PIVOT not in squares for squares in layer.values())
    return layer


def direct_route(board, squares):
    for path in CORRIDOR["ROUTES"](PIVOT, board, 9):
        try:
            GRAPH["verify_finish"](board, path, squares, b_has_walls=True)
        except AssertionError:
            continue
        return " ".join(map(NAME, path))
    return None


def verify(saved=None):
    evidence = load(FRONTIER["OUT"].name)
    root = REPLAY(evidence["history"])
    menu = ACTIONS(root)
    cases = {}
    for reply, tests in evidence["test_results"].items():
        winning_entrances = [head for head, test in tests.items() if "arrival" in test]
        if not winning_entrances:
            continue
        assert len(winning_entrances) == 1
        approach = winning_entrances[0] + " " + FRONTIER["SUFFIX"]
        a, b, turn, stocks, board = menu[reply]
        assert a == CELL("d5") and turn == 0 and stocks == (3, 2)
        path = GRAPH["path_cells"](approach)
        entry = FRONTIER["inspect"](menu[reply], path)
        assert entry == tests[winning_entrances[0]]
        assert entry["half_turn"] == 59
        layer = envelopes(board, path, b)
        compound = {}
        for spent, squares in sorted(layer.items()):
            if spent == 2:
                tree = {} if saved is None else saved[reply]["continuations"].get("2", {}).get("tree")
                if tree is not None:
                    try:
                        bound = CORRIDOR["route_tree"](board, squares, 2, tree, saved is None)
                    except RuntimeError:
                        assert saved is None
                    else:
                        compound["2"] = {"tree": tree, "half_turn": 60 + bound}
            else:
                name = str(spent)
                route = direct_route(board, squares) if saved is None else (
                    saved[reply]["continuations"].get(name, {}).get("route"))
                if route:
                    moves = GRAPH["path_cells"](route)
                    assert moves[0] == PIVOT
                    GRAPH["verify_finish"](board, moves, squares, b_has_walls=True)
                    compound[name] = {"route": route, "half_turn": 60 + 2 * len(moves) - 3}
        cases[reply] = {"approach": approach, "arrival": entry["half_turn"],
                        "B_squares_after_60": {str(k): sorted(map(NAME, v)) for k, v in layer.items()},
                        "continuations": compound}
    assert set(cases) == {"Hc5", "Hd5", "He4", "Hf4", "Vd5"}
    return {"history": evidence["history"], "cases": cases}


def main():
    assert sys.flags.optimize == 0
    record = sys.argv[1:] == ["--record"]
    assert record or not sys.argv[1:]
    stored = None if record else load(OUT.name)
    result = verify(None if record else stored["cases"])
    if record:
        OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    else:
        assert stored == result
    print({reply: {spent: cert["half_turn"] for spent, cert in case["continuations"].items()}
           for reply, case in result["cases"].items()})


if __name__ == "__main__":
    main()
