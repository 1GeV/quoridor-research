"""Compose the g5 and h4 pawn replies at the half-turn-41 d5 predecessor."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
BASE = run_path(str(HERE / "200-verify-ve3-pawn-first-one-spend.py"))
ACTIONS, REPLAY, CELL, load = (BASE[key] for key in ("ACTIONS", "REPLAY", "CELL", "load"))
OUT = HERE / "243-d5-pawn-replies-complete-check.json"


def compose():
    result = {}
    for stage, filename in (
        (214, "early-wall-order"), (215, "c5-pawn-approach"), (217, "i8-policy-transfer"),
        (218, "i8-vertical-repairs"), (219, "two-spend-pawn-transfer"), (220, "two-spend-exceptions"),
        (230, "far-three-spend-exact"), (232, "far-three-spend-residual"), (234, "two-spend-retreat"),
        (237, "i8-three-spend-complete"), (238, "two-spend-wall-exits"), (239, "c6-blocked-retreat-repairs"),
        (240, "two-spend-special-pivot-routes"), (241, "two-spend-special-core-routes"),
        (242, "two-spend-final-six"),
    ):
        result[stage] = load(f"{stage}-d5-{filename}-check.json")
    history = result[214]["history"]
    assert all(record["history"] == history for record in result.values())
    root = REPLAY(history)
    assert len(history) == 41 and root[:4] == (CELL("d5"), CELL("g4"), 1, (4, 4))
    menu = ACTIONS(root)
    pawns = {"f4", "g3", "g5", "h4"}
    assert len(menu) == result[214]["reply_count"] == 89
    assert pawns == {label for label in menu if label[0] not in "HV"}
    for reply in pawns:
        assert ACTIONS(menu[reply])["Vd3"] == REPLAY(history + [reply, "Vd3"])
    approach = result[215]
    assert approach["c5_A_turn_half_turn"] == 54
    assert approach["outside_f4_envelope"] == {
        "0": [], "1": ["i8"], "2": ["h8", "i7"],
        "3": ["g8", "h7", "i6"], "4": ["g7", "h6", "i3", "i5"],
    }
    assert all(set(approach["defender_layers"]["g3"][str(i)]) <=
               set(approach["defender_layers"]["f4"][str(i)]) for i in range(4))
    assert set(result[217]["open"]) == result[218]["policies"].keys()
    assert len(result[217]["policies"]) + len(result[218]["policies"]) == result[218]["covered"] == 80
    stationary = max(*result[217]["deadlines"].values(), *result[218]["bounds"].values())

    entries = result[219]
    assert not result[220]["open"]
    assert entries["open_pawn_starts"].keys() == result[220]["deadlines"].keys()
    assert entries["counts"]["legal_states"] == len(result[220]["deadlines"]) + len(entries["pawn_reply_covers"])
    assert result[230]["open"] and not result[232]["open"]
    assert set(result[230]["open"]) == result[232]["bounds"].keys()
    assert result[237]["all_covered"] and not result[237]["residual"]["open"]
    assert set(result[234]["B_pawn_targets_after_retreat"]) == {"g8", "h7", "i6", "i8"}
    assert result[234]["last_wall_deadline"] == 81
    shifted = max(4 + 83, 4 + max(result[237]["residual"]["bounds"].values()), result[234]["last_wall_deadline"])
    assert shifted == result[238]["retreat_deadline"] == 87

    residual = result[238]["residual"]
    assert not result[239]["open"]
    assert set(key for key in residual if key.startswith("c6/")) == result[239]["deadlines"].keys()
    assert len(residual) == len(result[239]["deadlines"]) + len(result[240]["open"]) + sum(result[240]["covered"].values())
    assert len(result[240]["open"]) == len(result[241]["open"]) + sum(result[241]["covered"].values())
    assert not result[242]["open"] and set(result[241]["open"]) == result[242]["deadlines"].keys()
    wall_deadline = max(shifted, result[240]["deadline"], result[241]["deadline"],
                        *result[239]["deadlines"].values(), *result[242]["deadlines"].values())
    extra = {"1": stationary, "2": max(wall_deadline, 79, *result[220]["deadlines"].values()),
             "3": 83, "4": approach["four_spent_deadline"]}
    deadline = max(91, *extra.values())
    complete = dict(result[214]["complete"], g3=91, g5=deadline, h4=deadline)
    assert complete.keys() <= menu.keys()
    return {"history": history, "immediate_replies": len(menu), "complete": complete,
            "extra_defender_square_deadlines": extra, "open": sorted(menu.keys() - complete.keys()),
            "unresolved_by_type": dict(Counter("wall" if label[0] in "HV" else "pawn"
                                                for label in menu.keys() - complete.keys()))}


def main():
    assert sys.flags.optimize == 0
    result = compose()
    if sys.argv[1:] == ["--record"]:
        OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    else:
        assert not sys.argv[1:] and load(OUT.name) == result
    print("Full-rule coverage", result["complete"])
    print("Remaining", result["unresolved_by_type"], "extra-square deadlines", result["extra_defender_square_deadlines"])


if __name__ == "__main__":
    main()
