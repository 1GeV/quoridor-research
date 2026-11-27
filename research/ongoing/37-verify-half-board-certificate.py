"""Independently verify the half-board response tables by graph traversal."""
from collections import deque
from hashlib import sha256
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
SLOTS = tuple((kind, column, gap) for kind, max_column in (("H", 3), ("V", 4))
              for column in range(1, max_column + 1) for gap in range(1, 9))
DUMMY = len(SLOTS)
GRID = tuple((column, row) for row in range(1, 10) for column in range(1, 6))


def edge(a, b):
    return min(a, b), max(a, b)


NEIGHBORS = {p: tuple(q for q in GRID if sum(abs(x - y) for x, y in zip(p, q)) == 1)
             for p in GRID}


def deleted_edges(slot):
    kind, c, r = slot
    if kind == "H":
        return (edge((c, r), (c, r + 1)), edge((c + 1, r), (c + 1, r + 1)))
    return (edge((c, r), (c + 1, r)), edge((c, r + 1), (c + 1, r + 1)))


EDGES = tuple(map(deleted_edges, SLOTS)) + ((),)


def compatible(i, j):
    x, y = SLOTS[i], SLOTS[j]
    return (x[0] == y[0] or x[1:] != y[1:]) and not set(EDGES[i]).intersection(EDGES[j])


AVAILABLE = tuple(frozenset(j for j in range(DUMMY) if compatible(i, j))
                  for i in range(DUMMY)) + (frozenset(range(DUMMY)),)


def connects(a, b, removed):
    seen = {a}
    work = [a]
    for p in work:
        if p == b:
            return True
        for q in NEIGHBORS[p]:
            if q not in seen and edge(p, q) not in removed:
                seen.add(q)
                work.append(q)
    return False


def check_file(gaps):
    file = HERE / ("37-half-board-" + "-".join(map(str, gaps)) + "-certificate.json")
    raw = file.read_bytes()
    cert = json.loads(raw)
    assert cert["gaps"] == list(gaps)
    guards = tuple(frozenset(SLOTS.index((kind, column, r))
                            for kind, column in (("H", 3), ("V", 4))) for r in gaps)
    lookup = {}
    for mask, uncovered, action, guard in cert["rows"]:
        assert 0 <= mask < 2 ** DUMMY and 0 <= action <= DUMMY and 0 <= guard < DUMMY
        key = mask, tuple(uncovered), action
        assert key not in lookup
        lookup[key] = guard

    checked, done, todo = set(), {0}, deque([0])
    all_actions = terminal_actions = 0
    while todo:
        mask = todo.popleft()
        placed = tuple(i for i in range(DUMMY) if mask & (1 << i))
        pending = tuple(i for i, options in enumerate(guards) if options.isdisjoint(placed))
        assert pending
        avail = frozenset(range(DUMMY)).intersection(*(AVAILABLE[i] for i in placed))
        removed = {e for i in placed for e in EDGES[i]}
        for action in (*sorted(avail), DUMMY):
            all_actions += 1
            after_a = tuple(i for i in pending if action not in guards[i])
            if not after_a:
                terminal_actions += 1
                continue
            key = mask, pending, action
            chosen = lookup[key]
            assert chosen in avail and chosen in AVAILABLE[action]
            eliminates = tuple(i for i in after_a if chosen in guards[i])
            assert len(eliminates) == 1
            new_closed = removed.union(EDGES[action], EDGES[chosen])
            assert all(connects(p, q, new_closed) for p, q in EDGES[chosen]), (gaps, key)
            checked.add(key)
            if len(after_a) > 1:
                after_mask = mask | (1 << chosen)
                if action != DUMMY:
                    after_mask |= 1 << action
                if after_mask not in done:
                    done.add(after_mask)
                    todo.append(after_mask)
    assert checked == lookup.keys()
    return {"gaps": gaps, "response_rows": len(checked), "all_A_actions": all_actions,
            "terminal_A_actions": terminal_actions, "certificate_sha256": sha256(raw).hexdigest()}


if __name__ == "__main__":
    print(json.dumps([check_file(gaps) for gaps in ((1, 4), (1, 4, 7), (1, 4, 8))], indent=2))
