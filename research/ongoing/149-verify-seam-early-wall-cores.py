"""Prove the five core families for three or four early defender walls."""
from functools import lru_cache
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
PREVIOUS = run_path(str(HERE / "148-verify-seam-two-wall-complete.py"))
GUIDE = PREVIOUS["GUIDE"]
PROBE = GUIDE["PROBE"]
GRAPH, RULES, CELL, NAME = (
    GUIDE[key] for key in ("GRAPH", "RULES", "CELL", "NAME")
)
REPLAY, load = PREVIOUS["REPLAY"], PREVIOUS["load"]
OUTPUT = HERE / "149-seam-early-wall-cores-check.json"
START = CELL("c5")
CORES = (
    ("Hb7", "Va8"), ("Ha8", "Vb7"), ("Ha8", "Vb8"),
    ("Ha8", "Hc7"), ("Hb7", "Vb8"),
)
MINIMAL_ROUTE_MENU = 10


def board_with(reference, core):
    board = reference
    for wall in core:
        board = GRAPH["add_wall"](board, wall)
    return board


def projected_defenders(board, layer):
    return layer & RULES["goal_component"](board, 1)


def legal_cut_names(board, path, defenders, do_check):
    if not do_check:
        return ()
    cutters = GRAPH["cut_trials"](board, GRAPH["path_edges"](path))
    return tuple(sorted(
        wall for wall, child in cutters
        if START in RULES["goal_component"](child, 9)
        and defenders & RULES["goal_component"](child, 1)
    ))


def choose_route(board, defenders, early_count, core_size):
    candidates = []
    for path in PROBE["candidates"](START, board, MINIMAL_ROUTE_MENU):
        try:
            GRAPH["verify_finish"](board, path, defenders, b_has_walls=early_count == 3)
        except AssertionError:
            continue
        cuts = legal_cut_names(board, path, defenders, core_size < early_count)
        candidates.append((len(cuts), len(path), cuts, tuple(map(NAME, path))))
    assert candidates, (board, defenders)
    _, _, cuts, route = min(candidates)
    return " ".join(route), cuts


def make_tree(reference, layer, early_count):
    @lru_cache(maxsize=None)
    def build(core):
        board = board_with(reference, core)
        ds = projected_defenders(board, layer)
        route, cuts = choose_route(board, ds, early_count, len(core))
        for cut in cuts:
            build(tuple(sorted((*core, cut))))
        return {"route": route, "early_cutters": list(cuts)}

    tree = {}
    queue = [tuple(sorted(core)) for core in CORES]
    while queue:
        core = queue.pop()
        key = "/".join(core)
        if key not in tree:
            result = build(core)
            tree[key] = result
            queue.extend(tuple(sorted((*core, wall))) for wall in result["early_cutters"])
    assert len(tree) <= 30
    return tree


def verify_tree(reference, layer, early_count, records):
    visited = set()

    @lru_cache(maxsize=None)
    def verified(core):
        assert 2 <= len(core) <= early_count
        key = "/".join(core)
        visited.add(key)
        row = records[key]
        board = board_with(reference, core)
        defenders = projected_defenders(board, layer)
        assert defenders and START in RULES["goal_component"](board, 9)
        path = GRAPH["path_cells"](row["route"])
        assert path[0] == START
        GRAPH["verify_finish"](board, path, defenders, b_has_walls=early_count == 3)
        cuts = legal_cut_names(board, path, defenders, len(core) < early_count)
        assert list(cuts) == row["early_cutters"]
        children = [verified(tuple(sorted((*core, wall)))) for wall in cuts]
        return max([2 * len(path) - 3, *children])

    deadlines = {"/".join(core): 54 + verified(tuple(sorted(core))) for core in CORES}
    assert visited == records.keys()
    return deadlines


def main():
    assert sys.flags.optimize == 0
    prefix = load(PREVIOUS["OUTPUT"].name)["prefix"]
    start = REPLAY(prefix)
    assert len(prefix) == 43 and start[:4] == (CELL("d5"), CELL("f4"), 1, (3, 4))
    reference = start[4]
    closed = RULES["closed"](reference)
    layers = [{start[1]}]
    for _ in range(3):
        layers.append({q for p in layers[-1] for q in GRAPH["neighbors"](p, closed)})
    assert [len(layer) for layer in layers] == [1, 4, 7, 11]
    write = sys.argv[1:] == ["--generate"]
    if not write:
        assert not sys.argv[1:]
        saved = load(OUTPUT.name)
    results = {}
    for early_count in (3, 4):
        layer = layers[6 - early_count]
        records = (make_tree(reference, layer, early_count) if write
                   else saved["cases"][str(early_count)]["nodes"])
        deadlines = verify_tree(reference, layer, early_count, records)
        assert max(deadlines.values()) == 73
        results[str(early_count)] = {"nodes": records, "deadlines": deadlines,
                                     "projection": sorted(map(NAME, layer))}
    report = {"prefix": prefix, "cases": results}
    if write:
        OUTPUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    else:
        assert saved == report
    print("Five core families verified for each stock.",
          [len(case["nodes"]) for case in results.values()], "checked nodes. Deadline 73.")


if __name__ == "__main__":
    main()
