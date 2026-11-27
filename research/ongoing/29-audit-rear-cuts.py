"""Audit the descending pawn policy in a relaxation of the standard graph."""
from pathlib import Path
from runpy import run_path
import json

original = run_path(str(Path(__file__).with_name("15-verify-vertical-policy.py")))
DIRECTIONS, IN, shift = (original[name] for name in ("DIRECTIONS", "IN", "shift"))


def availability(a, b, center_cuts, e1_mask):
    if b not in IN:
        return (False,)
    if a[0] == b[0] == 5:
        gap = min(a[1], b[1])
        return (not bool(center_cuts & (1 << (gap - 1))),)
    if a[1] == b[1] and a[1] in (1, 2):
        if sorted((a[0], b[0])) == [4, 5] and not e1_mask & 1:
            return (False,)
        if sorted((a[0], b[0])) == [5, 6] and not e1_mask & 2:
            return (False,)
    return (True, False)


def attacker_moves(a, b, center_cuts, e1_mask):
    moves = set()
    for d in DIRECTIONS:
        contact = shift(a, d)
        open_options = availability(a, contact, center_cuts, e1_mask)
        if True not in open_options:
            continue
        if contact != b:
            moves.add(contact)
            continue
        straight = shift(b, d)
        options = availability(b, straight, center_cuts, e1_mask)
        if True in options:
            moves.add(straight)
        if False in options:
            for orth in DIRECTIONS:
                if d[0] * orth[0] + d[1] * orth[1] == 0:
                    side = shift(b, orth)
                    if True in availability(b, side, center_cuts, e1_mask):
                        moves.add(side)
    return moves


def defender_reply(a, b, cuts, e1_mask):
    row = b[1]
    assert row >= 2 and cuts & ((1 << (row - 1)) - 1) == 0
    front = (5, row - 1)
    if a != front:
        return front, False
    if row > 2:
        return (5, row - 2), False
    if e1_mask:
        return (4 if e1_mask & 1 else 6, 1), False
    # A at e1 and no lateral edges in either of the lowest two rows
    # forces the inward edge open for A's static route.
    return (5, 3), True


def audit():
    # State components are A and B cells, e-file cut mask, e1 lateral
    # mask, and the number of retained A wall actions.
    layer = {((5, 1), (5, 9), 0, 3, 0)}
    report = []
    for i in range(1, 9):
        next_layer = set()
        moves_checked = wins = retreats = 0
        for a, b, cuts, old_mask, wall_actions in layer:
            for mask in range(4):
                if mask & old_mask != mask:
                    continue
                actions = set()
                if not cuts or mask == old_mask:
                    # Before a cut, old unrecorded paired walls may close
                    # endpoint lateral edges between retained rounds.
                    for dest in attacker_moves(a, b, cuts, mask):
                        actions.add((dest, cuts, wall_actions))
                if cuts:
                    actions.add((a, cuts, wall_actions + 1))
                for gap in range(b[1], 9):
                    flag = 1 << (gap - 1)
                    if not cuts & flag:
                        actions.add((a, cuts | flag, wall_actions + 1))
                for dest, next_cuts, next_wall_actions in actions:
                    assert dest[1] < 9, (i, a, b, cuts, old_mask, wall_actions, dest)
                    if dest == (5, 1) and mask == 0 and next_cuts & 2:
                        continue  # A would have no static goal route.
                    reply, retreat = defender_reply(dest, b, next_cuts, mask)
                    if retreat:
                        assert next_cuts & 2 == 0
                        assert i - next_wall_actions <= 7
                        retreats += 1
                    else:
                        assert reply in attacker_moves(b, dest, next_cuts, mask)
                        if reply[1] == 1:
                            wins += 1
                        else:
                            next_layer.add((dest, reply, next_cuts, mask, next_wall_actions))
                    moves_checked += 1
        report.append({"retained_round": i, "states": len(layer), "edges_checked": moves_checked,
                       "B_wins": wins, "retreat_finishes": retreats})
        layer = next_layer
    assert not layer
    return report


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))
