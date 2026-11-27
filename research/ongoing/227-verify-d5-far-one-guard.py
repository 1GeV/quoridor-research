"""Check one-guard policies with a separate exhausted-wall response."""
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
BASE = run_path(str(HERE / "224-verify-d5-far-obstruction-routes.py"))
GRAPH, RULES, CELL, NAME, REPLAY, load = (
    BASE[key] for key in ("GRAPH", "RULES", "CELL", "NAME", "REPLAY", "load")
)
OUT = HERE / "227-d5-far-one-guard-policies.json"
START = CELL("c5")
GUARDS = ("Ha7", "Hb8")


def verify(saved=None, completion=None):
    prior = load("222-d5-far-two-guard-completion-check.json") if completion is None else completion
    history = prior["history"]
    reference = REPLAY(history + ["g5", "Vd3"])[4]
    arriving = set(map(CELL, prior["defender_layers"][0]))
    templates = {} if saved is None else saved["templates"]
    for core in BASE["CORE"]:
        for guard in GUARDS:
            key = core + "/" + guard
            board = BASE["reference_layout"](reference, core, guard)
            if board is None or START not in RULES["goal_component"](board, 9):
                assert key not in templates
                continue
            incoming = arriving & RULES["goal_component"](board, 1)
            if not incoming:
                assert key not in templates
                continue
            closed = RULES["closed"](board)
            assert not incoming & (GRAPH["neighbors"](START, closed) | {START})
            destinations = {q for b in incoming for q in GRAPH["neighbors"](b, closed)}
            assert None is not prior["last_wall"][guard]["deadline"]
            if saved is None:
                routes = []
                paths = set(BASE["PROBE"]["candidates"](START, board, 11))
                for path in sorted(paths, key=lambda route: (len(route), route)):
                    try:
                        GRAPH["verify_finish"](board, path, destinations, b_has_walls=True)
                    except AssertionError:
                        continue
                    routes.append(" ".join(map(NAME, path)))
                if routes:
                    templates[key] = routes
            for route in templates.get(key, ()):
                path = GRAPH["path_cells"](route)
                assert path[0] == START
                GRAPH["verify_finish"](board, path, destinations, b_has_walls=True)
    return {"history": history, "templates": templates}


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
    print({key: len(routes) for key, routes in result["templates"].items()})


if __name__ == "__main__":
    main()
