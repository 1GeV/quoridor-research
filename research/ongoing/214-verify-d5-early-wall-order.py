"""Lift certified policies one move earlier by order and reserve comparisons."""
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
BASE = run_path(str(HERE / "200-verify-ve3-pawn-first-one-spend.py"))
ACTIONS, REPLAY, CELL, load = (BASE[key] for key in ("ACTIONS", "REPLAY", "CELL", "load"))
OUT = HERE / "214-d5-early-wall-order-check.json"


def compose():
    solved = load("213-ve3-frontier-composition-check.json")
    prefix = solved["history"][:-2]
    root = REPLAY(prefix)
    assert len(prefix) == 41
    assert root[:4] == (CELL("d5"), CELL("g4"), 1, (4, 4))
    menu = ACTIONS(root)
    assert len(menu) == 89
    assert sorted(menu) == load("174-d6-d5-first-seam-check.json")["B_replies"]
    after_hc3 = ACTIONS(menu["Hc3"])["Ve3"]
    assert solved["history"] == prefix + ["Hc3", "Ve3"]
    assert after_hc3 == REPLAY(solved["history"])
    assert ACTIONS(menu["Ve3"])["Hc3"] == after_hc3

    approach = load("100-d5-seam-transfer-check.json")
    reference_prefix = approach["history_before_A_repair"] + [approach["repair"]]
    assert len(reference_prefix) == 43 and approach["repair"] == "Vd3"
    repaired = REPLAY(reference_prefix)
    after_f4 = ACTIONS(menu["f4"])["Vd3"]
    assert after_f4 == repaired
    reference = ACTIONS(repaired)["g4"]
    branch = menu["Vd3"]
    assert branch[:3] == reference[:3] and branch[4] == reference[4]
    assert branch[3] == (4, 3) and reference[3] == (3, 4)

    references = ACTIONS(after_hc3)
    assert references.keys() == solved["deadlines"].keys()
    later_transfers = {}
    for wall, expected in sorted(references.items()):
        if wall[0] not in "HV":
            continue
        for first_a, later_b in (("Hc3", "Ve3"), ("Ve3", "Hc3")):
            own_placement = ACTIONS(menu[wall]).get(first_a)
            if own_placement is None:
                continue
            finished = ACTIONS(own_placement).get(later_b)
            if finished is None:
                continue
            assert finished == expected
            later_transfers[wall + "/" + first_a + "/" + later_b] = solved["deadlines"][wall]
    return {"history": prefix, "reply_count": len(menu),
            "complete": {"Hc3": solved["latest_finish"], "Ve3": solved["latest_finish"],
                         "f4": 91, "Vd3": 89},
            "Vd3_reference_history": reference_prefix + ["g4"],
            "Vd3_reference_stock": list(reference[3]),
            "Vd3_actual_stock": list(branch[3]),
            "conditional_wall_orders": later_transfers}


def main():
    assert sys.flags.optimize == 0
    result = compose()
    if sys.argv[1:] == ["--record"]:
        OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    else:
        assert not sys.argv[1:] and load(OUT.name) == result
    print("Fully solved", result["complete"], "of", result["reply_count"])
    print("Checked two-wall orders", len(result["conditional_wall_orders"]))


if __name__ == "__main__":
    main()
