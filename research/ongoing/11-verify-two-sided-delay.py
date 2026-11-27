"""Verify the finite geometry used in the opening delay theorem."""
from collections import Counter
from itertools import product
import json


CELLS = tuple(product(range(1, 10), repeat=2))
SLOTS = tuple((kind, x, y) for kind in "HV" for x in range(1, 9) for y in range(1, 9))
A_START, B_START = (5, 1), (5, 9)


def edge(p, q):
    return tuple(sorted((p, q)))


def wall_edges(slot):
    kind, x, y = slot
    if kind == "H":
        return frozenset(edge((u, y), (u, y + 1)) for u in (x, x + 1))
    return frozenset(edge((x, v), (x + 1, v)) for v in (y, y + 1))


EDGES = {slot: wall_edges(slot) for slot in SLOTS}
NEIGHBORS = {
    (x, y): tuple(p for p in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
                  if p in CELLS) for x, y in CELLS
}


def compatible(w, old):
    return all(not ((w[0] != v[0] and w[1:] == v[1:]) or EDGES[w] & EDGES[v])
               for v in old)


def deleted(walls):
    return frozenset(e for w in walls for e in EDGES[w])


def reaches(start, goal, closed):
    seen, queue = {start}, [start]
    for p in queue:
        if p[1] == goal:
            return True
        for q in NEIGHBORS[p]:
            if q not in seen and edge(p, q) not in closed:
                seen.add(q)
                queue.append(q)
    return False


def legal(w, walls, a):
    if not compatible(w, walls):
        return False
    closed = deleted((*walls, w))
    return reaches(a, 9, closed) and reaches(B_START, 1, closed)


def critical(j, walls, base):
    if j == 1:
        base = 5 if compatible(("H", 4, 5), walls) else 6
        return ("H", 4, base), base
    if j == 2:
        y = base if compatible(("H", 6, base), walls) else base + 1
        return ("H", 6, y), base
    return ("H", 2, 5), base


def verify_opening(preset):
    levels = Counter()
    defender_sets = {preset}
    states = [(A_START, (), preset, None)]
    for j, cap in enumerate((1, 1, 0), start=1):
        after = set()
        for a, aw, bw, base in states:
            walls = (*aw, *bw)
            closed = deleted(walls)
            if max(a[1], *(p[1] for p in NEIGHBORS[a])) >= 8:
                raise AssertionError("An opening pawn move needs jump verification")
            next_states = []
            if len(aw) <= cap:
                next_states.extend((q, aw) for q in NEIGHBORS[a] if edge(a, q) not in closed)
            if len(aw) < cap:
                next_states.extend((a, (*aw, w)) for w in SLOTS if legal(w, walls, a))
            for q, new_aw in next_states:
                after.add((q, new_aw, bw, base))
        states = []
        for a, aw, bw, base in sorted(after):
            walls = (*aw, *bw)
            w, row = critical(j, walls, base)
            assert legal(w, walls, a), (j, a, aw, bw, base, w)
            levels[(j, len(aw))] += 1
            states.append((a, aw, (*bw, w), row))
            defender_sets.add((*bw, w))
    return levels, defender_sets


def wait_templates():
    witnesses = {}
    for x, y in product(range(1, 9), (1, 4, 7)):
        w = ("V", x, y)
        verticals = (edge((u, v), (u, v + 1)) for u in (x, x + 1) for v in (y, y + 1))
        witnesses[w] = frozenset((*verticals, edge((x, y + 2), (x + 1, y + 2))))
    return witnesses


def verify_waits(defender_sets, preset):
    witnesses = wait_templates()

    def spoiled(v):
        return {w for w, path in witnesses.items() if not compatible(w, (v,)) or EDGES[v] & path}

    max_per_wall = max(len(spoiled(v)) for v in SLOTS)
    assert max_per_wall <= 3
    assert all(spoiled(w) == {w} for w in witnesses)
    preset_spoils = set().union(*(spoiled(v) for v in preset))
    assert len(preset_spoils) == len(preset)
    for ws in defender_sets:
        n = len(set().union(*(spoiled(v) for v in ws[len(preset):])))
        assert n <= min(3 * (len(ws) - len(preset)), 7), (ws, n)
    for j, k, c in product(range(1, 10), range(10), range(4)):
        if c <= j - 1 and k <= j and 24 <= len(preset) + 3 * k + min(3 * c, 7) + j - 1 - c:
            assert k >= 4
            assert j + k >= (11 if k == 4 else 10), (j, k, c)
    return max_per_wall


def main():
    trials = []
    for preset in ((), (("V", 1, 1),)):
        assert not preset or legal(preset[0], (), A_START)
        levels, defender_sets = verify_opening(preset)
        trials.append({
            "preliminary_wait": preset,
            "critical_positions": [
                {"defender_turn": j, "attacker_walls": k, "positions": n}
                for (j, k), n in sorted(levels.items())
            ],
            "critical_defender_wall_sequences": sorted(defender_sets),
            "wait_templates": len(wait_templates()),
            "maximum_templates_spoiled_by_one_wall": verify_waits(defender_sets, preset),
        })
    print(json.dumps(trials, indent=2))


if __name__ == "__main__":
    main()