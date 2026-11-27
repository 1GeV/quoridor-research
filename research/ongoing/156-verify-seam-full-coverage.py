"""Check the seam composition against the exact standard-opening prefix."""
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
PRIOR = run_path(str(HERE / "155-verify-seam-vb5-illegal-ha8.py"))
CELL, REPLAY, load = (PRIOR[key] for key in ("CELL", "REPLAY", "load"))
STAGE100 = run_path(str(HERE / "100-verify-d5-seam-transfer.py"))


def main():
    assert sys.flags.optimize == 0 and not sys.argv[1:]
    approach = load("100-d5-seam-transfer-check.json")
    history = approach["history_before_A_repair"]
    assert len(history) == 42 and history[-1] == "Vc4"
    assert REPLAY(history)[:4] == (CELL("d5"), CELL("f4"), 0, (4, 4))
    prefix = history + [approach["repair"]]
    assert approach["repair"] == "Vd3"
    assert REPLAY(prefix)[:4] == (CELL("d5"), CELL("f4"), 1, (3, 4))
    assert approach["A_route"] == "d5 d4 d3 c3 c4 c5".split()
    assert approach["bound_to_c5"] == 11
    assert not {CELL(square) for square in approach["final_B_squares"]} & {CELL("c5")}

    one = load("112-seam-vb6-final-one-wall-check.json")
    two = load("148-seam-two-wall-complete-check.json")
    three_standard = load("152-seam-three-wall-transposition-check.json")
    three_joint_cut = load("154-seam-joint-cut-transfer-check.json")
    three_vb5 = load(PRIOR["OUTPUT"].name)
    four = load("150-seam-four-early-walls-check.json")
    for record in (one, two, three_standard, three_joint_cut, three_vb5, four):
        assert record["prefix"] == prefix
    assert two["overall_two_wall_coverage"] == 3139 and two["remaining_triples"] == 0
    assert three_standard["obstruction_for_uncovered_transposition"] == [
        "Vb5 present", "Vb4 and Hc5 both present"]
    assert three_vb5["layout_count"] == 2829
    deadlines = {0: 71, 1: 79, 2: two["latest_finish_for_two_early_wall_projection"],
                 3: max(three_standard["deadline"], three_joint_cut["deadline"],
                        three_vb5["projected_vb5_deadline"]),
                 4: four["deadline"]}
    assert deadlines == {0: 71, 1: 79, 2: 91, 3: 91, 4: 77}

    predecessor = REPLAY(history[:-1])
    replies = STAGE100["ACTIONS"](predecessor)
    assert len(replies) == 95 and replies["Vc4"] == REPLAY(history)
    print("Seam composition verified. A deadlines by early B wall count:", deadlines)
    print("The certified Vc4 reply is one of", len(replies), "legal d5 replies.")


if __name__ == "__main__":
    main()
