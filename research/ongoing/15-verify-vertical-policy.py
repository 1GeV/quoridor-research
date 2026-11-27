"""Audit the vertical-wall policy in a geometry relaxation."""
from collections import Counter
import json

CENTER, BOTTOM, TOP = 5, 1, 9
DIRECTIONS = ((1, 0), (-1, 0), (0, 1), (0, -1))
IN = {(x, y) for x in range(1, 10) for y in range(1, 10)}
BOTTOM_LEFT = frozenset(((4, BOTTOM), (5, BOTTOM)))
BOTTOM_RIGHT = frozenset(((5, BOTTOM), (6, BOTTOM)))


def shift(point, direction):
    return point[0] + direction[0], point[1] + direction[1]


def availability(a, b, mask):
    if b not in IN:
        return frozenset((False,))
    if a[0] == b[0]:
        return frozenset((True,))
    edge = frozenset((a, b))
    if edge == BOTTOM_LEFT:
        return frozenset((bool(mask & 1),))
    if edge == BOTTOM_RIGHT:
        return frozenset((bool(mask & 2),))
    return frozenset((True, False))


def attacker_moves(a, b, mask):
    moves = set()
    for d in DIRECTIONS:
        contact = shift(a, d)
        if True not in availability(a, contact, mask):
            continue
        if contact != b:
            moves.add(contact)
            continue
        straight = shift(b, d)
        options = availability(b, straight, mask)
        if True in options:
            moves.add(straight)
        if False in options:
            for orth in DIRECTIONS:
                if d[0] * orth[0] + d[1] * orth[1] == 0:
                    side = shift(b, orth)
                    if True in availability(b, side, mask):
                        moves.add(side)
    return moves


def defender_reply(a, b, mask):
    front = (CENTER, b[1] - 1)
    if a != front:
        return front
    straight = (CENTER, b[1] - 2)
    if straight in IN:
        return straight
    if mask & 1:
        return (CENTER - 1, BOTTOM)
    if mask & 2:
        return (CENTER + 1, BOTTOM)
    return (CENTER, 3)


def main():
    layer = {((CENTER, BOTTOM), (CENTER, TOP), 3)}
    records = []
    for j in range(1, 9):
        after = set()
        checks = finishes = 0
        for a, b, old in layer:
            for mask in range(4):
                if (old & mask) != mask:
                    continue
                moves = attacker_moves(a, b, mask)
                assert moves
                for dest in moves:
                    assert dest[1] != TOP, (j, a, b, mask, dest)
                    reply = defender_reply(dest, b, mask)
                    assert reply in attacker_moves(b, dest, mask)
                    checks += 1
                    if reply[1] == BOTTOM:
                        finishes += 1
                    else:
                        after.add((dest, reply, mask))
        records.append({"pawn_round": j, "states": len(layer), "transitions": checks, "B_finishes": finishes})
        layer = after
    assert not layer
    print(json.dumps(records, indent=2))


if __name__ == "__main__":
    main()
