"""Reproduce the finite geometry in the twelve-turn opening delay proof (stdlib)."""
from itertools import product

FILES = range(9)
SLOTS = [(o, x, y) for o in "HV" for x in range(8) for y in range(1, 9)]
GUARDS = [('H', 3, 8), ('H', 4, 8)]
EARLY = ('H', 3, 2)


def edge(a, b):
    return tuple(sorted((a, b)))


def cuts(w):
    o, x, y = w
    if o == 'H':
        return {edge((c, y), (c, y + 1)) for c in (x, x + 1)}
    return {edge((x, r), (x + 1, r)) for r in (y, y + 1)}


def compatible(w, walls):
    return all(w[1:] != v[1:] and cuts(w).isdisjoint(cuts(v)) for v in walls)


def graph(rows, walls):
    cells = set(product(FILES, rows))
    blocked = set().union(*(cuts(v) for v in walls))
    return {p: {q for q in ((p[0]+1,p[1]), (p[0]-1,p[1]),
                            (p[0],p[1]+1), (p[0],p[1]-1))
                if q in cells and edge(p, q) not in blocked} for p in cells}


def component(g, start):
    seen = {start}
    todo = [start]
    while todo:
        for q in g[todo.pop()] - seen:
            seen.add(q)
            todo.append(q)
    return seen


def legal(w, walls, a):
    if not compatible(w, walls):
        return False
    g = graph(range(1, 10), walls + (w,))
    return (any(y == 9 for _, y in component(g, a))
            and any(y == 1 for _, y in component(g, (4, 9))))


def opening():
    def install(walls, a):
        for g in GUARDS:
            if g in walls or legal(g, walls, a):
                side = g[1]
                shuttle = edge((side, 9), (side+1, 9))
                assert not any(shuttle in cuts(v) for v in walls + (g,))
                assert all(not compatible(v, (g,)) for v in SLOTS if shuttle in cuts(v))
                return
        raise AssertionError(('guard unavailable', walls, a))

    install((), (4, 1))  # defender first
    for p in [(3, 1), (5, 1)]:
        install((), p)
    for w in SLOTS:
        assert legal(w, (), (4, 1))
        install((w,), (4, 1))
    assert legal(EARLY, (), (4, 2))
    second = graph(range(1, 10), (EARLY,))[(4, 2)]
    assert all(y < 3 for _, y in second)
    for p in second:
        install((EARLY,), p)
    n = len(second)
    for w in SLOTS:
        if legal(w, (EARLY,), (4, 2)):
            install((EARLY, w), (4, 2))
            n += 1
    return n


def check_ladders():
    # Translate every two-row strip to rows 4 and 5.
    j = 4
    cases = 0
    for w in [None] + [('V', c, r) for c in range(8) for r in (3, 4, 5)]:
        walls = () if w is None else (w,)
        for x in FILES:
            if w is not None and (x in (0, 8) or (w[2] == j and x in (1, 7))):
                continue
            for c in (x-1, x):
                h = ('H', c, j)
                if c not in range(8) or not compatible(h, walls):
                    continue
                g = graph((j, j+1), walls + (h,))
                if all(b in component(g, a) for a, b in cuts(h)):
                    break
            else:
                raise AssertionError(('ladder failed', w, x))
            cases += 1
    return cases


def count_delays():
    # Assume arrival by turn 12, count forced pre-goal lateral moves.
    for k in range(4):
        if k == 0:
            failures = 0
        elif k == 1:
            failures = 1
        else:
            failures = max((2*h + 3*(k-h))//2 for h in range(k+1))
        assert 6 - failures > 4 - k
        print(f'{k} attacker walls: at least {6-failures} lateral moves, budget {4-k}')


if __name__ == '__main__':
    assert __debug__, 'Run without -O'
    print('Opening: all 131 first actions and defender-first guard checked.')
    print('Legal second actions after e2, H(d,2):', opening())
    print('Two-row file/obstruction cases checked:', check_ladders())
    count_delays()

