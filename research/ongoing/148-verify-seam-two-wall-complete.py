"""Verify the two remaining wall triples and close the two-early-wall frontier."""
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
PRIOR = run_path(str(HERE / "147-verify-seam-b5-route-menu.py"))
STAGE146, GUIDE, GRAPH, RULES = (
    PRIOR[key] for key in ("PRIOR", "GUIDE", "GRAPH", "RULES")
)
load, add, B5 = (PRIOR[key] for key in ("load", "add", "B5"))
CELL, REPLAY = (STAGE146[key] for key in ("CELL", "REPLAY"))
OUTPUT = HERE / "148-seam-two-wall-complete-check.json"
CASES = {
    "Ha8/Vb7/Vd5": ("Vb7", ("Vb4", PRIOR["C6_BYPASS"])),
    "Ha8/Vb8/Vd5": ("Vb8", ("Vb5", PRIOR["CENTER"])),
}


def main():
    assert sys.flags.optimize == 0
    prior = load(PRIOR["OUTPUT"].name)
    prefix = prior["prefix"]
    start = REPLAY(prefix)
    assert len(prefix) == 43 and start[:4] == (CELL("d5"), CELL("f4"), 1, (3, 4))
    groups = {STAGE146["triple_key"](pair, reply)
              for pair, pending in prior["remaining_pairs"].items() for reply in pending}
    assert groups == CASES.keys()
    projection = {start[1]}
    closed = RULES["closed"](start[4])
    for _ in range(4):
        projection = {q for p in projection for q in GRAPH["neighbors"](p, closed)}
    assert len(projection) == 15
    proved = {}
    for key, (wall, plan) in CASES.items():
        assert "Vd5" in prior["remaining_pairs"][f"Ha8/{wall}"]
        suffix = ["e4", "d4", "f4", "d3", "e4", "c3", "f4", "c4",
                  "Ha8", "c5", wall, "b5", "Vd5"]
        history = prefix + suffix
        state = REPLAY(history)
        assert len(history) == 56 and state[:4] == (B5, CELL("f4"), 0, (3, 1))
        layout = start[4]
        for placed in key.split("/"):
            layout = add(layout, placed)
        assert layout == state[4]
        defenders = projection & RULES["goal_component"](layout, 1)
        assert defenders == projection
        bound = GUIDE["fixed_route"](layout, defenders, plan, True)
        assert bound == 11
        proved[key] = {"history": history, "plan": plan, "deadline": 56 + bound}
    layout_count = prior["overall_two_wall_coverage"] + len(prior["remaining_pairs"])
    assert layout_count == 3139
    result = {"prefix": prefix, "proved": proved, "new_parent_pairs": sorted(prior["remaining_pairs"]),
              "overall_two_wall_coverage": layout_count, "remaining_triples": 0,
              "latest_finish_for_two_early_wall_projection": 91}
    if sys.argv[1:] == ["--record"]:
        OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    else:
        assert not sys.argv[1:]
        assert load(OUTPUT.name) == json.loads(json.dumps(result))
    print("Both final triples verified by half-turn 67.")
    print("Coverage", layout_count, "/ 3139 two-early-wall layouts, combined deadline 91.")


if __name__ == "__main__":
    main()
