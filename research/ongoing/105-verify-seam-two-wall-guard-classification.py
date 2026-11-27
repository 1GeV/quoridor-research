"""Verify both two-wall alternatives to the west roof guard pair."""
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
BASE = run_path(str(HERE / "103-verify-seam-guarded-continuation.py"))
RULES, NAME, CELL, REPLAY, WALL = (BASE[k] for k in ("RULES", "NAME", "CELL", "REPLAY", "WALL"))

FALLBACKS = (
    ("Ha7", "Hb8", ("Ha8", "Va8", "Vb7", "Vb8"), ("Hc5",), "c5 c6 c7 c8 c9"),
    ("Hb8", "Ha7", ("Hb7", "Hc7", "Va8", "Vb7"), ("Vb4", "Vb5"), "c5 b5 b6 b7 a7 a8 a9"),
)


def main():
    assert not sys.flags.optimize
    audited = json.loads((HERE / "103-seam-guarded-continuation-check.json").read_text(encoding="utf-8"))
    prefix = audited["prefix"]
    repair = REPLAY(prefix)
    layout = repair[4]
    closed = RULES["closed"](layout)
    walks = [{repair[1]}]
    for _ in range(4):
        walks.append({q for b in walks[-1] for q in BASE["neighbors"](b, closed)})
    c5 = CELL("c5")
    results = []
    for guard, missing, expected_blockers, absent, route in FALLBACKS:
        only_guard = BASE["add_wall"](layout, guard)
        cases, tested = {}, 0
        for slot, trial in RULES["wall_layouts"](only_guard):
            label = slot[0] + NAME(slot[1:])
            if label == missing or c5 not in RULES["goal_component"](trial, 9):
                continue
            defenders = walks[4] & RULES["goal_component"](trial, 1)
            if not defenders:
                continue
            tested += 1
            if RULES["compatible"](WALL(missing), trial):
                complete = BASE["add_wall"](trial, missing)
                if c5 in RULES["goal_component"](complete, 9) and defenders <= RULES["goal_component"](complete, 1):
                    continue
            assert label in expected_blockers, (guard, label)
            history = prefix + [guard, "d4", "e4", "d3", "f4", "c3", "e4", "c4", "f4", "c5", label]
            example = REPLAY(history)
            assert example[4] == trial and example[:4] == (c5, CELL("f4"), 0, (3, 2))
            assert missing not in BASE["SEAM"]["ACTIONS"](example)
            cells = BASE["path_cells"](route)
            assert not RULES["closed"](trial) & BASE["path_edges"](cells)
            layers = {}
            for k in range(2, 5):
                projected = walks[k] & RULES["goal_component"](trial, 1)
                cuts = BASE["check_cuts"](trial, BASE["path_edges"](cells), c5, projected, absent)
                finish = BASE["verify_finish"](trial, cells, projected, b_has_walls=k > 2)
                layers[k] = {"B_squares": sorted(map(NAME, projected)), "initial_cuts": cuts,
                             "future": finish}
            cases[label] = {"history": history, "layers": layers}
        assert set(cases) == set(expected_blockers)
        results.append({"guard": guard, "missing": missing, "tested_two_wall_layouts": tested,
                        "absent_in_fallback": absent, "route": route,
                        "bound_from_A_turn": 2 * len(BASE["path_cells"](route)) - 3,
                        "blockers": cases})
    assert [row["tested_two_wall_layouts"] for row in results] == [76, 76]
    covered = sum(len(layer["B_squares"]) for row in results for case in row["blockers"].values()
                  for layer in case["layers"].values())
    assert covered == 264
    report = {"prefix": prefix, "projected_cases": covered, "cases": results}
    (HERE / "105-seam-two-wall-guard-classification-check.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print("Classified both two-wall menus and verified 264 fallback cases, including hidden extra walls.")


if __name__ == "__main__":
    main()

