"""Count safe vertical waits in a two-file strip."""
from itertools import product
import json


def v_starts_mask(starts):
    return starts | (starts << 1)


def components(gaps):
    label = [0]
    for i in range(8):
        label.append(label[-1] + ((gaps >> i) & 1))
    return label


def has_safe_wait(occupied, gaps, crossings):
    labels = components(gaps)
    uncovered = [y for y in range(9) if not ((occupied >> y) & 1)]
    for row in range(8):
        if (crossings >> row) & 1 or row not in uncovered or row + 1 not in uncovered:
            continue
        rest = {labels[t] for t in uncovered if t not in (row, row + 1)}
        if labels[row] in rest and labels[row + 1] in rest:
            return True
    return False


def main():
    minimal = {}
    for starts in range(256):
        if starts & (starts << 1):
            continue
        occupied = v_starts_mask(starts)
        for gaps in range(256):
            cross = gaps & ~starts
            subsets = [cross]
            while subsets[-1]:
                subsets.append((subsets[-1] - 1) & cross)
            for same_slot in subsets:
                key = starts.bit_count(), same_slot.bit_count()
                flank = (gaps ^ same_slot).bit_count()
                if key in minimal and minimal[key]["flank"] <= flank:
                    continue
                if not has_safe_wait(occupied, gaps, same_slot):
                    minimal[key] = {"flank": flank, "V": starts, "gaps": gaps, "crossings": same_slot}
    records = [{"verticals": v, "centered_H": c, **m} for (v, c), m in sorted(minimal.items())]
    frontier = [row for row in records if not any(
        other != row and all(other[k] <= row[k] for k in ("verticals", "centered_H", "flank"))
        for other in records
    )]
    from itertools import combinations_with_replacement
    allowed = (0, 1, 2, 5, 6, 7)  # H(d,y) and H(e,y) cut the center file
    summaries = []
    for horizontal in range(11):
        optimum, example = 128, None
        for multiset in combinations_with_replacement(allowed, horizontal):
            count = [multiset.count(i) for i in range(8)]
            minimal_v = 0
            for i in range(8):
                around = (count[i-1] if i else 0) + (count[i+1] if i+1 < 8 else 0)
                minimal_v += min(row["verticals"] for row in frontier
                                 if row["centered_H"] <= count[i] and row["flank"] <= around)
            if minimal_v < optimum:
                optimum, example = minimal_v, count
        summaries.append({"horizontal": horizontal, "vertical_lower_bound": optimum,
                          "total_wall_lower_bound": horizontal + optimum, "H_distribution": example})
    half_bounds = []
    for horizontal in range(8):
        optimum, example = 128, None
        for multiset in combinations_with_replacement((0, 1, 2), horizontal):
            count = [multiset.count(i) for i in range(4)]
            minimal_v = 0
            for i in range(4):
                around = (count[i-1] if i else 0) + (count[i+1] if i+1 < 4 else 0)
                minimal_v += min(row["verticals"] for row in frontier
                                 if row["centered_H"] <= count[i] and row["flank"] <= around)
            if minimal_v < optimum:
                optimum, example = minimal_v, count
        assert horizontal + optimum >= 8, (horizontal, optimum)
        half_bounds.append({"horizontal": horizontal, "vertical_lower_bound": optimum,
                            "total_wall_lower_bound": horizontal + optimum, "H_distribution": example})
    print(json.dumps({"strip_frontier": frontier, "board_bounds": summaries,
                      "half_bounds": half_bounds}, indent=2))




if __name__ == "__main__":
    main()
