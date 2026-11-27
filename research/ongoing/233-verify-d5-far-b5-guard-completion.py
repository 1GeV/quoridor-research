"""Try the west guard completion at the b5 wall-reply pivot."""
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
BASE = run_path(str(HERE / "176-verify-d6-hc3-b5-corridor.py"))
GRAPH, RULES, CELL, NAME, REPLAY, load = (
    BASE[key] for key in ("GRAPH", "RULES", "CELL", "NAME", "REPLAY", "load")
)
OUT = HERE / "233-d5-far-b5-guard-completion-check.json"
GUARDS = ("Ha7", "Hb8")
PIVOT = CELL("b5")


def verify(saved=None):
    source = load("215-d5-c5-pawn-approach-check.json")
    history = source["history"]
    ref = REPLAY(history + ["g5", "Vd3"])[4]
    defenders = set(map(CELL, source["outside_f4_envelope"]["2"]))
    assert defenders == set(map(CELL, ("h8", "i7")))
    closed = RULES["closed"](ref)
    layers = [defenders]
    for _ in range(2):
        assert not layers[-1] & (GRAPH["neighbors"](PIVOT, closed) | {PIVOT})
        targets = {q for b in layers[-1] for q in GRAPH["neighbors"](b, closed)}
        assert all(q[1] != 1 and q != PIVOT for q in targets)
        layers.append(targets)
    all_squares = set.union(*layers)
    pair = ref
    for guard in GUARDS:
        edges = RULES["rules"]["EDGES"][GRAPH["WALL"](guard)]
        assert all_squares.isdisjoint(set().union(*edges))
        pair = GRAPH["add_wall"](pair, guard)
    paths = []
    if saved is None:
        for path in BASE["ROUTES"](PIVOT, pair, 9):
            try:
                GRAPH["check_cuts"](pair, GRAPH["path_edges"](path), PIVOT, all_squares)
                GRAPH["verify_finish"](pair, path, all_squares, b_has_walls=True)
            except AssertionError:
                continue
            paths.append(" ".join(map(NAME, path)))
    else:
        paths = saved["direct_routes"]
    for named_path in paths:
        path = GRAPH["path_cells"](named_path)
        assert path[0] == PIVOT
        GRAPH["check_cuts"](pair, GRAPH["path_edges"](path), PIVOT, all_squares)
        GRAPH["verify_finish"](pair, path, all_squares, b_has_walls=True)
    spent = {}
    for guard in GUARDS:
        tree = {} if saved is None else saved["last_wall"][guard]["tree"]
        bound = None
        if saved is None or tree:
            try:
                bound = 58 + BASE["route_tree"](GRAPH["add_wall"](ref, guard), defenders, 4,
                    tree, saved is None, budget=4, pivot=PIVOT, pawn_rank_cap=27)
            except (AssertionError, RuntimeError) as error:
                assert saved is None
                print("Last wall after", guard, error, flush=True)
                tree = {}
        spent[guard] = {"tree": tree, "deadline": bound}
    return {"history": history, "defender_layers": [sorted(map(NAME, row)) for row in layers],
            "direct_routes": sorted(paths), "last_wall": spent}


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
    print("Protected b5 routes with both guards", result["direct_routes"])
    print("Spent-wall deadlines", {g: row["deadline"] for g, row in result["last_wall"].items()})


if __name__ == "__main__":
    main()
