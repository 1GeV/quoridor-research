"""Check the retreat to c5 after the third wall at a two-spend entrance."""
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
SPENT = run_path(str(HERE / "150-verify-seam-four-early-walls.py"))
GRAPH, RULES, CELL, NAME, REPLAY, load = (
    SPENT[key] for key in ("GRAPH", "RULES", "CELL", "NAME", "REPLAY", "load")
)
OUT = HERE / "234-d5-two-spend-retreat-check.json"


def verify(saved=None):
    earlier = load("215-d5-c5-pawn-approach-check.json")
    history = earlier["history"]
    reference = REPLAY(history + ["g5", "Vd3"])[4]
    closed = RULES["closed"](reference)
    c5 = CELL("c5")
    defenders = set(map(CELL, earlier["outside_f4_envelope"]["2"]))
    covered = set(map(CELL, earlier["outside_f4_envelope"]["3"]))
    assert set(map(NAME, defenders)) == {"h8", "i7"}
    assert not defenders & ({c5} | GRAPH["neighbors"](c5, closed))
    next_squares = {q for b in defenders for q in GRAPH["neighbors"](b, closed)}
    assert all(q[1] != 1 for q in next_squares)
    assert next_squares - covered == {CELL("i8")}
    tree = {} if saved is None else saved["last_wall_tree"]
    bound = None
    if saved is None or tree:
        try:
            bound = 4 + SPENT["visit_tree"](reference, defenders, saved is None, tree,
                additional_routes=tuple(case[3] for case in GRAPH["CASES"]))
        except (AssertionError, RuntimeError) as error:
            assert saved is None
            print("Last-wall retreat gap", error, flush=True)
            tree = {}
    return {"history": history, "B_at_wall_reply": sorted(map(NAME, defenders)),
            "B_pawn_targets_after_retreat": sorted(map(NAME, next_squares)),
            "already_covered_targets": sorted(map(NAME, covered & next_squares)),
            "remaining_target": "i8", "last_wall_tree": tree, "last_wall_deadline": bound}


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
    print("Retreat B targets", result["B_pawn_targets_after_retreat"])
    print("Last wall deadline", result["last_wall_deadline"], "nodes", len(result["last_wall_tree"]))


if __name__ == "__main__":
    main()
