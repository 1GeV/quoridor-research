"""Check the pawn part of the timing-correction proof in a finite relaxation."""
from pathlib import Path
from runpy import run_path
import json

HERE = Path(__file__).resolve().parent
rules = run_path(str(HERE / "29-audit-rear-cuts.py"))
attacker_moves = rules["attacker_moves"]
defender_reply = rules["defender_reply"]
ALL_LATERAL_MASKS = range(4)
START = ((5, 1), (5, 9), 0, 3, 0)
CORRECTION_PAWNS = ((5, 4), (5, 6))


def enumerate_actions(a, b, cuts, old_mask, after_waits):
    for mask in ALL_LATERAL_MASKS:
        if mask & old_mask != mask:
            continue
        if mask == old_mask or after_waits:
            for dest in attacker_moves(a, b, cuts, mask):
                yield dest, cuts, mask, 0
        if not after_waits:
            yield a, cuts, mask, 1
        for gap in range(b[1], 9):
            flag = 1 << (gap - 1)
            if not cuts & flag:
                yield a, cuts | flag, mask, 1


def audit():
    report = []
    corrections = set()
    layer = {START}
    for phase, length, total_pawn_budget in (("initial", 8, 8), ("after_correction", 5, 5)):
        if phase == "after_correction":
            layer = corrections
        for round_number in range(1, length + 1):
            new_layer = set()
            checked = finishes = retreats = corrected = 0
            after_waits = phase == "after_correction" and round_number == 1
            for a, b, cuts, old_mask, pawn_moves in layer:
                for dest, next_cuts, mask, wall in enumerate_actions(a, b, cuts, old_mask, after_waits):
                    if dest == (5, 1) and mask == 0 and next_cuts & 2:
                        continue  # A would have no static route.
                    assert dest[1] != 9, (phase, round_number, a, b, dest)
                    checked += 1
                    p = pawn_moves + 1 - wall
                    if (phase == "initial" and round_number == 4 and p == 3
                            and (dest, b) == CORRECTION_PAWNS and next_cuts == 0):
                        corrections.add((dest, b, 0, mask, 0))
                        corrected += 1
                        continue
                    reply, retreat = defender_reply(dest, b, next_cuts, mask)
                    if retreat:
                        assert not next_cuts & 2
                        assert p + 1 <= total_pawn_budget
                        retreats += 1
                    else:
                        assert reply in attacker_moves(b, dest, next_cuts, mask)
                        if reply[1] == 1:
                            assert p <= total_pawn_budget
                            finishes += 1
                        else:
                            new_layer.add((dest, reply, next_cuts, mask, p))
            report.append({"phase": phase, "round": round_number, "states": len(layer),
                           "A_actions_checked": checked, "B_wins": finishes,
                           "B_retreat_finishes": retreats, "corrections": corrected})
            layer = new_layer
        assert not layer
    return report


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))
