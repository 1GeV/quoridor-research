"""Local row geometry and four-lateral trace count. No game search."""
from itertools import combinations_with_replacement


def horizontal_layouts():
    for mask in range(256):
        if not mask & (mask << 1):
            yield [a for a in range(8) if mask & (1 << a)]


def verify_straight():
    checks = 0
    for anchors in horizontal_layouts():
        covered = {f for a in anchors for f in (a, a + 1)}
        for x in set(range(9)) - covered:
            partners = {y for y in (x - 1, x + 1) if 0 <= y <= 8}
            if not partners <= covered:
                y = min(partners - covered)
                after = covered | {x, y}
                assert len(after) <= 8 and any(f not in after for f in range(9))
            else:
                assert len(anchors) >= len(partners)
                if x in (0, 8):
                    assert partners.isdisjoint({3, 4, 5})
            checks += 1
    return checks


def verify_edge_traces():
    counts = [0] * 5
    for ranks in combinations_with_replacement(range(1, 9), 4):
        pivots = set(ranks) - {1}
        counts[len(pivots)] += 1
        if len(pivots) <= 2:
            assert 7 - len(pivots) >= 5
            continue
        assert 4 - len(set(ranks)) < 2
        for direction in (-1, 1):
            charged = []
            for j in range(2, 9):
                steps = sum(r <= j for r in ranks)
                x = 4 + direction * steps
                if j not in pivots:
                    charged.append(j)
                elif j != 2 and 0 < x < 8:
                    outer = x + direction
                    for prior_steps in range(steps):
                        old = 4 + direction * prior_steps
                        assert abs(outer - old) >= 2
                    assert outer not in {3, 4, 5}
                    charged.append(j)
            assert len(charged) >= 5
    return counts


if __name__ == "__main__":
    assert __debug__
    print("Open-file/local-layout pairs:", verify_straight())
    print("Four-lateral rank multisets by tested pivot count:", verify_edge_traces())
