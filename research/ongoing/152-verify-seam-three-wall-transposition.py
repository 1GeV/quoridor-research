"""Check the board hypotheses for transferring the completed two-wall policy."""
from collections import Counter
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
PRIOR = run_path(str(HERE / "151-verify-seam-last-wall-transfer.py"))
GRAPH, RULES, CELL, NAME, REPLAY, load = (
    PRIOR[key] for key in ("GRAPH", "RULES", "CELL", "NAME", "REPLAY", "load")
)
OUTPUT = HERE / "152-seam-three-wall-transposition-check.json"


def cutters(reference, target):
    start = CELL("c5")
    return {wall: start in RULES["goal_component"](trial, 9)
            for wall, trial in GRAPH["cut_trials"](
                reference, GRAPH["path_edges"]((start, CELL(target))))}


def main():
    assert sys.flags.optimize == 0
    passed = load(PRIOR["OUTPUT"].name)
    complete = load("148-seam-two-wall-complete-check.json")
    audit = load("113-seam-two-wall-pawn-transfer-check.json")
    assert passed["prefix"] == complete["prefix"] == audit["prefix"]
    assert complete["overall_two_wall_coverage"] == 3139
    assert complete["remaining_triples"] == 0
    reference = REPLAY(audit["prefix"])
    closed = RULES["closed"](reference[4])
    layers = [{reference[1]}]
    for _ in range(4):
        layers.append({q for b in layers[-1] for q in GRAPH["neighbors"](b, closed)})
    for target in ("b5", "c6"):
        square = CELL(target)
        assert not layers[3] & ({square} | GRAPH["neighbors"](square, closed))
        assert passed["families"][target]["deadline"] == 81
    assert len(layers[3]) == 11 and len(layers[4]) == 15
    assert all(point[1] > 1 for point in layers[4])
    cuts = {target: cutters(reference[4], target) for target in ("b5", "c6")}
    assert cuts == {"b5": {"Vb4": True, "Vb5": True}, "c6": {"Hb5": False, "Hc5": True}}
    assert not RULES["compatible"](GRAPH["WALL"]("Vb4"), (GRAPH["WALL"]("Vb5"),))

    # Audit the two eligible pair categories used by the proof.
    methods = Counter()
    for row in audit["layout_audit"]:
        walls = set(row["walls"])
        method = row["first_A_start"]
        if walls & {"Ha7", "Hb8"}:
            assert method == "stage105"
        elif not walls & {"Vb4", "Vb5"}:
            assert method == "b5"
        elif "Vb4" in walls and "Hc5" not in walls:
            assert method == "c6"
        methods[method] += 1
    assert dict(methods) == audit["counts"]

    result = {"prefix": audit["prefix"], "three_move_B_projection": sorted(map(NAME, layers[3])),
              "four_move_B_projection": sorted(map(NAME, layers[4])),
              "A_edge_cutters_and_retained_route": cuts, "prior_pair_classes": dict(methods),
              "deadline": max(complete["latest_finish_for_two_early_wall_projection"], 81),
              "obstruction_for_uncovered_transposition": [
                  "Vb5 present", "Vb4 and Hc5 both present"
              ]}
    if sys.argv[1:] == ["--record"]:
        OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    else:
        assert not sys.argv[1:]
        assert load(OUTPUT.name) == result
    print("Verified two-wall transposition hypotheses for b5 and c6.")
    print("Covered three-wall families win by half-turn", result["deadline"])


if __name__ == "__main__":
    main()
