from functools import cache
from itertools import combinations
from math import comb
import json

START_A, START_B = (4, 8), (4, 0)
DIRECTIONS = ((0, 1), (0, -1), (1, 0), (-1, 0))

def step(square, direction):
    dest = tuple(a + b for a, b in zip(square, direction))
    return dest if all(0 <= value <= 8 for value in dest) else None

def all_a_moves(a, b):
    possible = set()
    for dx, dy in DIRECTIONS:
        adjacent = step(a, (dx, dy))
        if adjacent is None:
            continue
        if adjacent != b:
            possible.add(adjacent)
            continue
        # Allow both jump forms. Every legal move on any actual layout is
        # included, even when walls change which jump has precedence.
        for direction in ((dx, dy), (dy, dx), (-dy, -dx)):
            destination = step(b, direction)
            if destination is not None:
                possible.add(destination)
    return possible

def forced_b_move(a, b):
    x, y = b
    assert x == 4 and y < 8
    forward = (x, y + 1)
    if a != forward:
        return forward
    if y < 7:
        return (x, y + 2)
    # Straight jump goes offboard. The fixed edge to d1 is open.
    return (x - 1, 8)

@cache
def verify(a, b, turn):
    if b[1] == 8:
        return 0
    assert a[1] > 0 and a != b
    if turn == 1:
        return 1 + verify(a, forced_b_move(a, b), 0)
    replies = all_a_moves(a, b)
    assert replies
    return 1 + max(verify(reply, b, 1) for reply in replies)

bound = verify(START_A, START_B, 0)
assert bound == 16

def edges(wall):
    kind, x, y = wall
    if kind == 'H':
        return (((x, y), (x, y + 1)), ((x + 1, y), (x + 1, y + 1)))
    return (((x, y), (x + 1, y)), ((x, y + 1), (x + 1, y + 1)))

required = {((4,y), (4,y+1)) for y in range(8)} | {((3,8), (4,8))}
walls = {('V', x, y) for y in (0, 2, 4, 6) for x in range(8)} | {
    ('H', x, y) for y in (1, 3, 5, 7) for x in (0, 2, 5, 7)}
assert len(walls) == 48
assert { (kind, 7-x, y) for kind,x,y in walls } == walls
for first, second in combinations(walls, 2):
    assert not set(edges(first)) & set(edges(second))
    assert first[1:] != second[1:]
for wall in walls:
    assert not required.intersection(edges(wall))

print(json.dumps({
    'provedBWinInAdditionalHalfTurns': bound,
    'abstractPositionsChecked': verify.cache_info().currsize,
    'reachableZeroStockLayouts': comb(48,20),
    'reachableZeroStockReflectionClasses': (comb(48,20)+comb(24,10)) // 2,
}, indent=2))
