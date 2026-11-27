"""Stage 74: replay a shared geometry certificate and an independent race clock."""
from collections import deque
from functools import cache
import argparse
import json
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
S = run_path(str(HERE / "72-verify-all-second-lower.py"))
P = S["s"]
H, V = S["H"], S["V"]
name, cell, near, legal, deleted = (S[k] for k in ("name", "cell", "near", "legal", "deleted"))
slots = S["slots"]
cells = tuple(sorted(P["RULES"]["NEIGHBORS"]))
pairings = {**{w: V(1, 3) for w in (H(8, 2), *(V(x, 3) for x in range(4, 8)))},
            **{V(x, 3): H(8, 2) for x in range(1, 4)}}
A, B, prefix = P["S61"]["entry"]()
assert (name(A), name(B)) == ("g7", "d3")


def entries():
    for entry in P["upper_entries"]:
        assert legal(entry, prefix, (A, B))
        layout = (*prefix, entry)
        assert legal(H(6, 2), layout, (A, B))
        yield entry, (7 if entry[0] == "H" else 6), (*layout, H(6, 2))


def geometry_graph(layout, floor):
    return frozenset((p, q) for p, q in deleted(layout) if min(p[1], q[1]) >= floor)


def geometry_starts(floor):
    return set(cells) - {A} - ({cell("g6")} if floor == 6 else set())


def moves(p, b, floor, closed):
    return {q for q in P["movable"](p, b, closed) if q[1] >= floor}


def make_table(closed, floor, starts):
    @cache
    def choose(p, b, n):
        if n:
            for q in sorted(moves(p, b, floor, closed), key=lambda q: (-q[1], q[0])):
                if q[1] == 9 or all(choose(q, r, n - 1) is not None
                                    for r in sorted(P["projected"](b, q, closed))):
                    return q
        return None

    result = {}
    pending = [(A, b, 8) for b in starts]
    while pending:
        key = p, b, n = pending.pop()
        if key in result:
            continue
        q = choose(p, b, n)
        assert q is not None
        result[key] = q
        if q[1] != 9:
            pending.extend((q, r, n - 1) for r in P["projected"](b, q, closed))
    if floor == 6:
        assert choose(A, cell("g6"), 8) is None
    choose.cache_clear()
    return [[name(p), name(b), n, name(q)] for (p, b, n), q in sorted(result.items())]


def replay_table(closed, floor, starts, records):
    table = {(cell(p), cell(b), n): cell(q) for p, b, n, q in records}
    assert len(table) == len(records)
    seen = set()
    pending = [(A, b, 8) for b in starts]
    while pending:
        key = p, b, n = pending.pop()
        if key in seen:
            continue
        assert 1 <= n <= 8 and floor <= p[1] < 9 and p != b
        seen.add(key)
        q = table[key]
        assert q in moves(p, b, floor, closed)
        if q[1] != 9:
            assert n > 1
            pending.extend((q, r, n - 1) for r in P["projected"](b, q, closed))
    assert seen == table.keys()
    return len(seen)


def race_distances(closed, floor):
    """Reversed BFS. Every shortcut is reversible and costs one action."""
    ordinary = {p: set(near(p, closed)) for p in cells}
    distance = {p: 0 for p in cells if p[1] == 1}
    todo = deque(distance)
    while todo:
        p = todo.popleft()
        next_cells = ordinary[p].copy()
        for m in ordinary[p]:
            if m[1] >= floor:
                next_cells.update(ordinary[m] - {p})
        for q in next_cells:
            if q not in distance:
                distance[q] = distance[p] + 1
                todo.append(q)
    return distance


def final_wall_clock(layout, b, wall, floor, shape):
    assert A[1] - b[1] >= 2
    assert legal(wall, layout, (A, b))
    actual = (*layout, wall)
    assert geometry_graph(actual, floor) == shape
    closed = deleted(actual)
    starts = {b, *near(b, closed)}
    assert starts <= geometry_starts(floor)
    dist = race_distances(closed, floor)
    return {name(q): dist.get(q, 82) for q in sorted(starts)}


def run(make):
    path = HERE / "74-shared-roof-sprints-certificate.json"
    tables = {} if make else json.loads(path.read_text(encoding="utf-8-sig"))
    output = {}
    for entry, floor, layout in entries():
        label = repr(entry)
        shape = geometry_graph(layout, floor)
        starts = geometry_starts(floor)
        if make:
            tables[label] = make_table(shape, floor, starts)
        n = replay_table(shape, floor, starts, tables[label])
        clocks = {}
        for first, last in sorted(pairings.items()):
            assert P["stays_below"](first, floor) and legal(first, layout, (A, B))
            distances = final_wall_clock((*layout, first), B, last, floor, shape)
            assert min(distances.values()) == 8
            clocks[repr(first)] = {"A_wall": last, "clock": distances}
        output[label] = {"floor": floor, "sprint_roots": len(starts),
                         "sprint_nodes": n, "clocks": clocks}
    assert tables.keys() == output.keys()
    if make:
        path.write_text(json.dumps(tables, separators=(",", ":")) + "\n", encoding="utf-8")
    return {"entries": len(output), "proved_branches": sum(len(x["clocks"]) for x in output.values()),
            "sprint_nodes": sum(x["sprint_nodes"] for x in output.values()),
            "deadline": 39, "layouts": output}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--generate", action="store_true")
    print(json.dumps(run(parser.parse_args().generate), indent=2))

