from collections import deque
from itertools import combinations
import json
from pathlib import Path

expected = json.loads(Path('result.json').read_text(encoding='utf-8-sig'))
slots = [(kind, x, y) for kind in "HV" for y in range(8) for x in range(8)]

def compatible(one, two):
    a, x, y = one
    b, u, v = two
    if a != b:
        return (x, y) != (u, v)
    return not ((y == v and abs(x - u) <= 1) if a == 'H'
                else (x == u and abs(y - v) <= 1))

def mirror(wall):
    a, x, y = wall
    return a, 7 - x, y

def edges(wall):
    a, x, y = wall
    if a == 'H':
        return (((x, y), (x, y + 1)), ((x + 1, y), (x + 1, y + 1)))
    return (((x, y), (x + 1, y)), ((x, y + 1), (x + 1, y + 1)))

def connected(start, target, removed):
    queue = deque([start])
    seen = {start}
    while queue:
        x, y = queue.popleft()
        if y == target:
            return True
        for u, v in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= u <= 8 and 0 <= v <= 8 and (u, v) not in seen:
                if tuple(sorted(((x, y), (u, v)))) not in removed:
                    seen.add((u, v))
                    queue.append((u, v))
    return False

legal_pairs = 0
orbits = set()
for a, b in combinations(slots, 2):
    if not compatible(a, b):
        continue
    blocked = set(edges(a) + edges(b))
    if connected((4, 0), 8, blocked) and connected((4, 8), 0, blocked):
        legal_pairs += 1
        pair = frozenset((a, b))
        reflection = frozenset((mirror(a), mirror(b)))
        orbits.add(min(tuple(sorted(pair)), tuple(sorted(reflection))))

safe = [w for w in slots if all(not (s[0] == t[0] == 4) for s, t in edges(w))]
adjacency = [sum(1 << j for j, w in enumerate(safe) if i < j and compatible(a, w))
             for i, a in enumerate(safe)]

def set_bits(mask):
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask ^= low

count = 0
for i, neighbors in enumerate(adjacency):
    for j in set_bits(neighbors):
        common = adjacency[j] & neighbors
        for k in set_bits(common):
            count += (adjacency[k] & common).bit_count()

mirror_candidates = [(w, mirror(w)) for w in safe if w < mirror(w)]
fixed = sum(all(compatible(a, b) for a, b in combinations((*p, *q), 2))
            for p, q in combinations(mirror_candidates, 2))
assert (legal_pairs, len(orbits), count, fixed) == (
    expected['legalPairs'], expected['duplicateOrbits'],
    expected['fourWallBoards'], expected['mirrorFixedFour'])
print('Independent coordinate and bit-mask checks matched all four counts.')
