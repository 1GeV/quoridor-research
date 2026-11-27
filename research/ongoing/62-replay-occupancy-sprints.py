"""Replay the Stage 62 certificate without calling its policy generator."""
import json
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
S61 = run_path(str(HERE / "61-verify-upper-ranks.py"))
S56, RULES = S61["S56"], S61["RULES"]
cell, deleted, movable = (S56[key] for key in ("cell", "deleted", "movable"))
edge, neighbors = RULES["edge"], RULES["NEIGHBORS"]


def open_neighbors(p, closed):
    return {q for q in neighbors[p] if edge(p, q) not in closed}


def unpack(rows, key, value):
    table = {key(row): value(row) for row in rows}
    assert len(table) == len(rows)
    return table


def replay_plan(a, b, layout, candidates, proof, *, floor, limit, stock, check_augmentation=None):
    if check_augmentation is None:
        check_augmentation = S61["augmented_routes"]
    assert check_augmentation(layout, candidates, a)
    assert proof["floor"] == floor
    preparation = unpack(proof["preparation"],
                         lambda row: (row[0], cell(row[1])),
                         lambda row: tuple(row[2]))
    entries = unpack(proof["sprint_enters"],
                     lambda row: (row[0], cell(row[1])), lambda row: row[2])
    sprint = unpack(proof["sprint"], lambda row: (row[0], cell(row[1]), cell(row[2]), row[3]),
                    lambda row: cell(row[4]))
    assert not preparation.keys() & entries.keys()
    masks = {}

    def with_mask(mask):
        assert 0 <= mask < (1 << len(candidates))
        if mask not in masks:
            masks[mask] = (*layout, *(w for i, w in enumerate(candidates) if mask & (1 << i)))
        return masks[mask]

    seen = set()
    todo = [(0, b)]
    start_sprints = []
    while todo:
        key = mask, defender = todo.pop()
        if key in seen:
            continue
        seen.add(key)
        assert defender[1] > 1
        if key in entries:
            start_sprints.append((mask, a, defender, entries[key]))
            continue
        assert a[1] - defender[1] >= 2
        wall = preparation[key]
        bit = 1 << candidates.index(wall)
        assert not (mask & bit)
        assert S56["can_place"](wall, with_mask(mask), (a, defender))
        next_mask = mask | bit
        closed = deleted(with_mask(next_mask))
        todo.extend((next_mask, q) for q in open_neighbors(defender, closed) | {defender})
    assert seen == (preparation.keys() | entries.keys())
    assert max(mask.bit_count() for mask, _ in entries) == proof["max_preparation_turns"]
    assert max(entries.values()) == proof["max_sprint_turns"]
    assert max(mask.bit_count() + n for (mask, _), n in entries.items()) == proof["max_total_A_turns"]
    assert proof["max_total_A_turns"] <= limit
    assert proof["max_preparation_turns"] <= stock
    used = set()
    fixed = {mask: deleted(with_mask(mask)) for mask, _ in entries}
    while start_sprints:
        key = mask, attacker, defender, n = start_sprints.pop()
        if key in used:
            continue
        used.add(key)
        assert n >= 1 and floor <= attacker[1] < 9 and defender[1] > 1
        assert attacker != defender
        q = sprint[key]
        closed = fixed[mask]
        assert q[1] >= floor and q in set(movable(attacker, defender, closed))
        if q[1] == 9:
            continue
        near = open_neighbors(defender, closed)
        possible = {defender} | (near - {q})
        if q in near:
            possible |= open_neighbors(q, closed) - {defender}
        assert all(p[1] > 1 for p in possible) and n >= 2
        start_sprints.extend((mask, q, p, n - 1) for p in possible)
    assert used == sprint.keys()
    return len(preparation), len(entries), len(used)


if __name__ == "__main__":
    certificate = json.loads((HERE / "62-occupancy-sprints-check.json").read_text(encoding="utf-8-sig"))
    a, b, initial = S61["entry"]()
    expected = {w for w in S61["upper_replies"](a, b, initial)
                if S61["upper_ranks"](deleted((*initial, w))).get(a) != 6}
    assert len(expected) == 6
    seen = set()
    for record in certificate["results"]:
        w = tuple(record["B_wall"])
        assert w in expected and w not in seen
        seen.add(w)
        counts = replay_plan(
            a, b, (*initial, w), tuple(map(tuple, record["candidate_walls"])), record["result"],
            floor=7 if w[0] == "H" else 6, limit=10 if w == ("H", 1, 8) else 14, stock=8,
        )
        print(w, *counts)
    assert seen == expected
