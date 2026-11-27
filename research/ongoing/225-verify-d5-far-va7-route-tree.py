"""Classify the early Va7 layouts using protected paths with one B wall live."""
from functools import lru_cache
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
CATALOG = run_path(str(HERE / "224-verify-d5-far-obstruction-routes.py"))
GRAPH, RULES, CELL, NAME, REPLAY, load = (
    CATALOG[key] for key in ("GRAPH", "RULES", "CELL", "NAME", "REPLAY", "load")
)
OUT = HERE / "225-d5-far-va7-route-tree-check.json"
START = CELL("c5")


def verify(saved=None, start_labels=None):
    base = load(CATALOG["OUT"].name)
    history = base["history"]
    starts = base["defender_squares"] if start_labels is None else start_labels
    incoming = set(map(CELL, starts))
    reference = GRAPH["add_wall"](REPLAY(history + ["g5", "Vd3"])[4], "Va7")
    tree = {} if saved is None else saved["tree"]
    seen = set()

    @lru_cache(maxsize=None)
    def visit(tracked):
        key = "/".join(tracked)
        assert len(tracked) <= 2
        seen.add(key)
        board = reference
        for wall in tracked:
            board = GRAPH["add_wall"](board, wall)
        defenders = incoming & RULES["goal_component"](board, 1)
        assert START in RULES["goal_component"](board, 9) and defenders

        def cuts(path):
            if len(tracked) == 2:
                return []
            return sorted(label for label, trial in GRAPH["cut_trials"](board, GRAPH["path_edges"](path))
                          if START in RULES["goal_component"](trial, 9)
                          and defenders & RULES["goal_component"](trial, 1))

        if saved is None:
            options = []
            for path in CATALOG["PROBE"]["candidates"](START, board, 11):
                try:
                    GRAPH["verify_finish"](board, path, defenders, b_has_walls=True)
                except AssertionError:
                    continue
                blockers = cuts(path)
                options.append((len(blockers), len(path), tuple(map(NAME, path)), blockers))
            if options:
                _, _, path, blockers = min(options)
                tree[key] = {"route": " ".join(path), "early_cutters": blockers}
            else:
                tree[key] = {"open": True}
        record = tree[key]
        if "open" in record:
            assert record == {"open": True}
            return 0
        path = GRAPH["path_cells"](record["route"])
        assert path[0] == START
        GRAPH["verify_finish"](board, path, defenders, b_has_walls=True)
        blockers = cuts(path)
        assert blockers == record["early_cutters"]
        children = [visit(tuple(sorted((*tracked, wall)))) for wall in blockers]
        return max(2 * len(path) - 3, *children) if children else 2 * len(path) - 3

    bound = visit(())
    assert seen == tree.keys()
    return {"history": history, "tree": tree, "latest_for_covered": 54 + bound,
            "open_cores": sorted(key for key, node in tree.items() if "open" in node)}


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
    print("Va7 route nodes", len(result["tree"]), "open", result["open_cores"],
          "bound", result["latest_for_covered"])


if __name__ == "__main__":
    main()
