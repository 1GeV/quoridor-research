"""Verify the Stage 104 completion of one missing west roof guard."""
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
BASE = run_path(str(HERE / "103-verify-seam-guarded-continuation.py"))
SEAM = BASE["SEAM"]
RULES, NAME, CELL, REPLAY, WALL = (BASE[k] for k in ("RULES", "NAME", "CELL", "REPLAY", "WALL"))
ACTIONS = SEAM["ACTIONS"]
ADD_WALL = BASE["add_wall"]
PATH = BASE["path_cells"]
FINISH = BASE["verify_finish"]

CONTACT_POLICY = (
    ("c4", "c4 c3 b3 b4 b5 b6 b7 c7 c8 b8 a8 a9", "d3"),
    ("c3", "c3 b3 b4 b5 b6 b7 c7 c8 b8 a8 a9", "b3"),
    ("b4", "b4 b5 b6 b7 c7 c8 b8 a8 a9", "b5"),
    ("b6", "b6 b7 c7 c8 b8 a8 a9", "b7"),
    ("c7", "c7 c8 b8 a8 a9", "c8"),
    ("b8", "b8 a8 a9", "a8"),
)


def contact_case(position):
    """Replay all live B actions at each branch of the contact policy."""
    tables = []
    bound = 0
    for step, (move, route, exception) in enumerate(CONTACT_POLICY):
        after_move = ACTIONS(position)[move]
        assert isinstance(after_move, tuple)
        replies = ACTIONS(after_move)
        assert all(isinstance(child, tuple) for child in replies.values())
        assert exception in replies
        cells = PATH(route)
        covered = {}
        for action, child in replies.items():
            if action == exception:
                continue
            FINISH(child[4], cells, {child[1]}, b_has_walls=child[3][1] > 0)
            covered[action] = 2 * len(cells) - 3
        assert set(covered) | {exception} == replies.keys()
        tables.append({"A_plays": move, "exceptional_B_reply": exception,
                       "route_after_other_replies": route, "reply_bounds": covered})
        bound = max(bound, 2 * (step + 1) + max(covered.values()))
        position = replies[exception]
    assert CELL("a9") in RULES["movable"](position[0], position[1], RULES["closed"](position[4]))
    assert "A-wins" in ACTIONS(position)
    bound = max(bound, 2 * len(CONTACT_POLICY) + 1)
    assert [1 + len(row["reply_bounds"]) for row in tables] == [68, 69, 70, 71, 75, 73]
    return {"policy": tables, "final_A_move": "a9", "bound": bound}


def main():
    assert not sys.flags.optimize
    audited = json.loads((HERE / "103-seam-guarded-continuation-check.json").read_text(encoding="utf-8"))
    prefix = audited["prefix"]
    after_repair = REPLAY(prefix)
    c5 = CELL("c5")
    closed = RULES["closed"](after_repair[4])
    walks = [{after_repair[1]}]
    for _ in range(6):
        walks.append({q for b in walks[-1] for q in BASE["neighbors"](b, closed)})
    # By the Stage 103 approach, all B pawn actions through turn 54
    # are ordinary. At least one B guard has been spent, so B took
    # at most five pawn steps. A's guard placement leaves A at c5.
    before_turn_56 = set.union(*walks[2:6])
    assert not before_turn_56 & (BASE["neighbors"](c5, closed) | {c5})
    assert all(b[1] > 1 for k in range(3, 7) for b in walks[k])

    contact_history = prefix + ["Ha7", "d4", "f5", "d3", "e5", "c3", "Hc5", "c4",
                                "Vb4", "c5", "d5", "Hb8", "d4"]
    contact = REPLAY(contact_history)
    assert len(contact_history) == 56
    assert contact[:4] == (c5, CELL("d4"), 0, (2, 1))
    combined = ADD_WALL(ADD_WALL(after_repair[4], "Ha7"), "Hb8")

    reports = []
    for included, excluded, _, route in BASE["CASES"]:
        reference = combined
        for wall in included:
            reference = ADD_WALL(reference, wall)
        cells = PATH(route)
        assert not RULES["closed"](reference) & BASE["path_edges"](cells)
        rows = {}
        for k in range(3, 7 - len(included)):
            defenders = set(walks[k])
            # In the only exceptional case B used exactly three B walls,
            # one west guard and the two named extras. The board is exact.
            contact_result = None
            if included == ("Hc5", "Vb4") and k == 4:
                assert CELL("d4") in defenders and reference == contact[4]
                defenders.remove(CELL("d4"))
                contact_result = contact_case(contact)
            initial_cuts = BASE["check_cuts"](reference, BASE["path_edges"](cells), c5,
                                             defenders, excluded)
            finish_layers = FINISH(reference, cells, defenders, b_has_walls=(k > 3))
            rows[k] = {"B_squares": sorted(map(NAME, defenders)), "B_stock": k - 3,
                       "initial_cuts": initial_cuts, "future": finish_layers,
                       "contact_policy_at_d4": contact_result}
        bound = 2 * len(cells) - 3
        assert all(row["contact_policy_at_d4"] is None or row["contact_policy_at_d4"]["bound"] <= bound
                   for row in rows.values())
        reports.append({"present": included, "absent": excluded, "route": route,
                        "bound_from_half_turn_56": bound, "layers": rows})
    covered = sum(len(row["B_squares"]) + int(row["contact_policy_at_d4"] is not None)
                  for report in reports for row in report["layers"].values())
    assert covered == 157
    result = {"prefix": prefix, "contact_history": contact_history, "cases": reports,
              "total_projected_cases": covered, "latest_winning_half_turn": 79}
    (HERE / "104-seam-complete-one-guard-check.json").write_text(
        json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print("Verified 157 stock-and-square cases and 426 exact contact replies. Latest finish: half-turn 79.")


if __name__ == "__main__":
    main()

