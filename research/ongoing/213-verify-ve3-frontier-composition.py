"""Compose all legal replies to Ve3 using the verified b5 frontier proofs."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
MODEL = run_path(str(HERE / "200-verify-ve3-pawn-first-one-spend.py"))
ACTIONS, REPLAY, CELL, load = (MODEL[key] for key in ("ACTIONS", "REPLAY", "CELL", "load"))
OUT = HERE / "213-ve3-frontier-composition-check.json"


def compose():
    entrance = load("197-ve3-he4-switch-check.json")
    history = entrance["history"]
    root = REPLAY(history)
    assert len(history) == 43 and root[:4] == (CELL("d5"), CELL("g4"), 1, (3, 3))
    replies = ACTIONS(root)
    assert len(replies) == 80
    old = load("192-d6-d5-east-composition-check.json")
    assert old["history"] == history + ["Vd4"]
    deadlines = {"Vd4": old["latest_finish"]}

    by_route = load("196-ve3-other-entrance-continuations-check.json")
    by_route["Hf4"] = load("195-ve3-hf4-continuation-check.json")
    fixed = load("194-ve3-b5-exit-check.json")
    assert fixed["history"] == history and set(fixed["cases"]) == set(by_route)
    for wall, result in by_route.items():
        assert result["history"] == history + [wall]
        assert not (result["zero_spent_open"] or result["one_spent_pawn_targets_open"])
        deadlines[wall] = max(*result["absolute_deadlines"].values(), result["last_wall_finish_by"],
                              fixed["cases"][wall]["continuations"]["2"]["half_turn"])

    sample = load("198-ve3-two-entrance-finishes-check.json")
    assert set(sample) <= set(entrance["covered"])
    patched = load("208-ve3-early-wall-composition-check.json")
    assert patched["history"] == history
    for wall, proof in sample.items():
        if proof["normal"]["complete"] and proof["detour"]["complete"]:
            deadlines[wall] = max(proof["normal"]["deadline"], proof["detour"]["deadline"])
        else:
            deadlines[wall] = patched["cases"][wall]["full_deadline"]
    walls = {reply for reply in replies if reply[0] in "HV"}
    assert walls == deadlines.keys() and all(deadlines.values())

    detour = load("202-ve3-pawn-first-he4-check.json")
    projection = load("209-ve3-all-spent-direct-check.json")
    bounds = load("210-ve3-two-spend-b6-check.json")
    three_stock = load("204-ve3-three-stock-cut-repairs-check.json")
    pool = load("211-ve3-pair-coverage-check.json")
    residual = load("212-ve3-pair-residual-check.json")
    assert all(row["history"] == history for row in (detour, projection, bounds, three_stock, pool, residual))
    pawns = set(replies) - walls
    assert pawns == set(detour["by_first_pawn"]) == {"f4", "g3", "g5", "h4"}
    assert pawns <= set(entrance["covered"])
    assert set(three_stock["complete"]) == set(projection["layers"]["0"])
    assert not three_stock["unresolved"]
    assert not any(projection["b6_contact_before_next_B_turn"].values())
    assert all(not row["not_in_prior_layer"] for row in bounds["pawn_tests"].values())
    assert not residual["open"]
    assert residual["ranks"].keys() == {pair + "/" + q for pair, row in pool["gaps"].items() for q in row}
    assert sum(pool["counts"][key] for key in ("one_wall_reference_children",
                                               "exact_second_wall_children",
                                               "open_positions")) == pool["counts"]["legal_positions"]
    assert pool["counts"]["open_positions"] == len(residual["ranks"])
    single = load("206-ve3-second-wall-replies-check.json")
    transferred = load("207-ve3-ha7-c6-transfer-check.json")
    assert single["history"] == transferred["history"] == history
    reference_deadlines = [t for row in by_route.values() for t in row["absolute_deadlines"].values()]
    reference_deadlines.extend(t for row in sample.values()
                               for t in row["normal"]["live"]["absolute_deadlines"].values())
    pair_deadline = max(*reference_deadlines, 62 + max(residual["ranks"].values()),
                        *(row["latest"] for row in single["layouts"].values()),
                        transferred["Vb6_b3_Ha7_deadline"], transferred["stock_zero_deadline"],
                        *three_stock["complete"].values())
    pawn_deadlines = {"He4_detour": detour["complete_deadline"],
                      "direct_0_spent": max(three_stock["complete"].values()),
                      "direct_1_spent": max(max(three_stock["complete"].values()), pair_deadline),
                      "direct_2_spent": max(pair_deadline, bounds["last_wall_deadline"]),
                      "direct_3_spent": projection["all_spent_deadline"]}
    for reply in pawns:
        deadlines[reply] = max(pawn_deadlines.values())
    assert deadlines.keys() == replies.keys()
    return {"history": history, "stocks": [3, 3], "B_to_move": True,
            "wall_replies": len(walls), "pawn_replies": len(pawns), "deadlines": deadlines,
            "pawn_layer_deadlines": pawn_deadlines,
            "wall_histogram": dict(Counter(str(deadlines[wall]) for wall in walls)),
            "latest_finish": max(deadlines.values())}


def main():
    assert sys.flags.optimize == 0
    result = compose()
    if sys.argv[1:] == ["--record"]:
        OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    else:
        assert not sys.argv[1:] and load(OUT.name) == result
    print("Covered", result["wall_replies"], "wall replies and", result["pawn_replies"],
          "pawn replies by", result["latest_finish"])
    print(result["pawn_layer_deadlines"], result["wall_histogram"])


if __name__ == "__main__":
    main()
