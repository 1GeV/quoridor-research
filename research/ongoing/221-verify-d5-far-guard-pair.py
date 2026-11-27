"""Widen the west guard routes to the far, live one-wall c5 arrivals."""
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
MODEL = run_path(str(HERE / "200-verify-ve3-pawn-first-one-spend.py"))
GRAPH = MODEL["MODEL"]
CELL, NAME, REPLAY, RULES, load = (
    MODEL[key] for key in ("CELL", "NAME", "REPLAY", "RULES", "load")
)
OUT = HERE / "221-d5-far-guard-pair-check.json"


def verify():
    data = load("215-d5-c5-pawn-approach-check.json")
    repaired = REPLAY(data["history"] + ["g5", "Vd3"])[4]
    closed = RULES["closed"](repaired)
    c5 = CELL("c5")
    incoming = set(map(CELL, data["outside_f4_envelope"]["3"]))
    assert incoming == set(map(CELL, ("g8", "h7", "i6")))
    assert not incoming & (GRAPH["neighbors"](c5, closed) | {c5})
    pawn_results = {q for b in incoming for q in GRAPH["neighbors"](b, closed)}
    assert all(q[1] > 1 for q in incoming | pawn_results)
    layers = {"arrived": (incoming, True),
              "after_guard_pawn": (pawn_results, True),
              "after_guard_wall": (incoming, False)}
    paired = GRAPH["add_wall"](GRAPH["add_wall"](repaired, "Ha7"), "Hb8")
    checks = {}
    for name, (squares, has_wall) in layers.items():
        checks[name] = {}
        for included, absent, _, route in GRAPH["CASES"]:
            reference = paired
            for wall in included:
                reference = GRAPH["add_wall"](reference, wall)
            path = GRAPH["path_cells"](route)
            assert path[0] == c5
            key = "/".join(included)
            try:
                assert not RULES["closed"](reference) & GRAPH["path_edges"](path)
                cuts = GRAPH["check_cuts"](reference, GRAPH["path_edges"](path), c5, squares, absent)
                continuation = GRAPH["verify_finish"](reference, path, squares, b_has_walls=has_wall)
            except AssertionError as error:
                checks[name][key] = {"gap": str(error)}
            else:
                checks[name][key] = {"initial_cuts": cuts, "route": route,
                                     "verification": continuation, "rank": 2 * len(path) - 3}
    return {"history": data["history"], "start_squares": sorted(map(NAME, incoming)),
            "pawn_squares_after_guard": sorted(map(NAME, pawn_results)), "checks": checks}


def main():
    assert sys.flags.optimize == 0
    result = verify()
    if sys.argv[1:] == ["--record"]:
        OUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert not sys.argv[1:] and load(OUT.name) == result
    print({key: {case: node.get("rank", node.get("gap")) for case, node in entries.items()}
           for key, entries in result["checks"].items()})


if __name__ == "__main__":
    main()
