from itertools import combinations_with_replacement
from pathlib import Path
import json

with Path(__file__).with_name("16-strip-wait-check.json").open(encoding="utf-8-sig") as f:
    frontier = json.load(f)["strip_frontier"]


def bounds(boundaries, limit, forced_anchor=None):
    results = []
    for number in range(limit + 1):
        minimum, example = None, None
        for multiset in combinations_with_replacement(range(boundaries - 1), number):
            count = [multiset.count(i) for i in range(boundaries)]
            if forced_anchor is not None and count[forced_anchor] < 2:
                continue
            verticals = 0
            for i in range(boundaries):
                scans = (count[i-1] if i else 0) + (count[i+1] if i+1 < boundaries else 0)
                verticals += min(row["verticals"] for row in frontier
                                 if row["centered_H"] <= count[i] and row["flank"] <= scans)
            if minimum is None or verticals < minimum:
                minimum, example = verticals, count
        results.append({"H": number, "V": minimum, "total": number + minimum if minimum is not None else None,
                        "example": example})
    return results


results = {"narrow": bounds(3, 4), "wide_all": bounds(5, 10), "wide_forced": bounds(5, 10, 3)}
if __name__ == "__main__":
    print(json.dumps(results, indent=2))
