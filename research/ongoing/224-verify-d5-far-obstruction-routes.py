"""Certify short finishes on references containing the two-guard obstruction cores."""
import json
from pathlib import Path
from runpy import run_path
import sys
from time import perf_counter

HERE = Path(__file__).resolve().parent
BASE = run_path(str(HERE / "221-verify-d5-far-guard-pair.py"))
PROBE = run_path(str(HERE / "111-probe-seam-vb4.py"))
GRAPH, RULES, CELL, NAME, REPLAY, load = (
    BASE[key] for key in ("GRAPH", "RULES", "CELL", "NAME", "REPLAY", "load")
)
OUT = HERE / "224-d5-far-obstruction-route-catalog.json"
CORE = ("Ha8", "Hb7", "Va7", "Vb8", "Hc7", "Va8", "Vb7", "Hc5/Vb6")
PREPARATIONS = (None, "Ha7", "Hb8", "Ha8", "Hb7", "Va7", "Vb8", "Hc7", "Va8",
                "Vb7", "Hc5", "Vb6", "Vb4", "Vb5")
C5 = CELL("c5")


def reference_layout(board, core, prep):
    for label in core.split("/"):
        board = GRAPH["add_wall"](board, label)
    if prep is not None:
        if not RULES["compatible"](GRAPH["WALL"](prep), board):
            return None
        board = GRAPH["add_wall"](board, prep)
    return board


def check_route(board, prep, incoming, path):
    assert path[0] == C5
    assert not RULES["closed"](board) & GRAPH["path_edges"](path)
    if prep is not None:
        GRAPH["check_cuts"](board, GRAPH["path_edges"](path), C5, incoming)
        defenders = GRAPH["project"](incoming, C5, RULES["closed"](board))
    else:
        defenders = incoming
    GRAPH["verify_finish"](board, path, defenders, b_has_walls=True)
    return 2 * len(path) - 3 + 2 * bool(prep)


def verify(saved=None):
    data = load(BASE["OUT"].name)
    incoming = set(map(CELL, data["start_squares"]))
    history = data["history"]
    board = REPLAY(history + ["g5", "Vd3"])[4]
    plans = {core: [] for core in CORE} if saved is None else saved["route_catalog"]
    assert plans.keys() == set(CORE)
    if saved is None:
        until = perf_counter() + 22
        for core in CORE:
            for prep in PREPARATIONS:
                if perf_counter() > until:
                    break
                trial = reference_layout(board, core, prep)
                if trial is None or C5 not in RULES["goal_component"](trial, 9):
                    continue
                if not incoming & RULES["goal_component"](trial, 1):
                    continue
                options = []
                known = {GRAPH["path_cells"](case[3]) for case in GRAPH["CASES"]}
                candidates = set(PROBE["candidates"](C5, trial, 9)) | known
                for path in sorted(candidates, key=lambda p: (len(p), p)):
                    try:
                        rank = check_route(trial, prep, incoming, path)
                    except AssertionError:
                        continue
                    options.append({"preparation": prep, "route": " ".join(map(NAME, path)), "rank": rank})
                    if len(options) == 6:
                        break
                plans[core].extend(options)
    for core, catalog in plans.items():
        for plan in catalog:
            trial = reference_layout(board, core, plan["preparation"])
            assert trial is not None
            assert check_route(trial, plan["preparation"], incoming,
                               GRAPH["path_cells"](plan["route"])) == plan["rank"]
    return {"history": history, "defender_squares": data["start_squares"], "route_catalog": plans}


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
    print({core: len(plans) for core, plans in result["route_catalog"].items()})


if __name__ == "__main__":
    main()
