"""Check the finite seam data for the Lean wall-block rotation lemma."""
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
PREVIOUS = run_path(str(HERE / "172-verify-d6-commutation-seam.py"))
ACTIONS, CELL, REPLAY, load, pawn = (
    PREVIOUS[key] for key in ("ACTIONS", "CELL", "REPLAY", "load", "pawn")
)
RULES, GRAPH = (PREVIOUS[key] for key in ("RULES", "GRAPH"))
OUTPUT = HERE / "173-seam-first-pawn-rotation-check.json"
A_STEPS = ("d5", "d4", "d3", "c3", "c4", "c5")


def fixtures():
    earlier = load("172-d6-commutation-seam-check.json")
    actual_prefix = earlier["prefix"] + ["Vc4", "Vd3"]
    reference_prefix = actual_prefix + ["f4", "d5"]
    seam = load("100-d5-seam-transfer-check.json")
    assert reference_prefix != seam["history_before_A_repair"] + [seam["repair"]]
    start = REPLAY(actual_prefix)
    assert REPLAY(reference_prefix) == REPLAY(seam["history_before_A_repair"] + [seam["repair"]])
    assert start[:4] == (CELL("d6"), CELL("g4"), 1, (3, 4))
    f4 = CELL("f4")
    route = GRAPH["path_cells"]("d6 " + " ".join(A_STEPS))
    assert f4 not in route and route[0] == start[0]
    assert all(a[1] not in {1, 9} for a in route)
    assert GRAPH["EDGE"](start[1], f4) not in RULES["closed"](start[4])
    assert GRAPH["path_edges"](route).isdisjoint(RULES["closed"](start[4]))
    exact_first_replies = ACTIONS(start)
    sample_walls = []
    examples = []
    state = start
    for count in range(5):
        actual = list(actual_prefix)
        reference = list(reference_prefix)
        for j, wall in enumerate(sample_walls):
            actual.extend((wall, A_STEPS[j]))
            reference.append(wall)
            if j + 1 < count:
                reference.append(A_STEPS[j + 1])
        actual.append("f4")
        if count == 0:
            actual.append("d5")
        assert len(actual) == len(reference)
        assert REPLAY(actual) == REPLAY(reference)
        assert REPLAY(actual)[1] == f4
        examples.append({"prior_walls": count, "actual": actual, "reference": reference})
        if count == 4:
            break
        for label, state_after_wall in sorted(ACTIONS(state).items()):
            if label[0] not in "HV":
                continue
            after_step = pawn(state_after_wall, CELL(A_STEPS[count]))
            if after_step and pawn(after_step, f4):
                sample_walls.append(label)
                state = after_step
                break
        else:
            raise AssertionError("No sample wall with f4 still available")

    eligible_first_walls = []
    for label, child in exact_first_replies.items():
        if label[0] not in "HV":
            continue
        after_d5 = pawn(child, CELL("d5"))
        if after_d5 is not None and (arrival := pawn(after_d5, f4)) is not None:
            assert arrival == ACTIONS(REPLAY(reference_prefix))[label]
            eligible_first_walls.append(label)
    return {"prefix": actual_prefix, "reference_prefix": reference_prefix,
            "ordinary_A_route": ["d6", *A_STEPS], "sample_transfers": examples,
            "first_wall_menu_with_transfer_at_44": sorted(eligible_first_walls)}


def main():
    assert sys.flags.optimize == 0
    result = fixtures()
    if sys.argv[1:] == ["--record"]:
        OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    else:
        assert not sys.argv[1:] and load(OUTPUT.name) == result
    print("Verified all wall-block lengths up to four and",
          len(result["first_wall_menu_with_transfer_at_44"]), "one-wall transfers.")


if __name__ == "__main__":
    main()
