"""Compare full three-wall replay with the release-time count for a fixed descent."""
from collections import Counter
from itertools import combinations
import json
from math import prod
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
G = run_path(str(HERE / "frontier-vb7-c6-guarded-routes.py"))
LEGAL, CELL, EDGE, EDGES = (G[key] for key in ("LEGAL", "CELL", "EDGE", "EDGES"))
COMPATIBLE, COMPONENT, ORDER = (G[key] for key in ("COMPATIBLE", "COMPONENT", "ORDER"))


def key_of(walls):
    return tuple(sorted(walls, key=ORDER))


def explicit(root):
    counts = Counter()
    last_walls = Counter()
    for first, a_turn in LEGAL(root).items():
        if len(first) != 3:
            continue
        for second, after_second in LEGAL(LEGAL(a_turn)["c7"]).items():
            if len(second) != 3:
                continue
            for third, final in LEGAL(LEGAL(after_second)["c6"]).items():
                if len(third) != 3:
                    continue
                assert final[:4] == (CELL("c6"), CELL("h4"), 0, (4, 2))
                counts[final[4]] += 1
                last_walls[(final[4], third)] += 1
    return counts, last_walls


def release_time_counts(root):
    a, b, turn, stock, layout = root
    path = [a, CELL("c7"), CELL("c6")]
    edges = [EDGE(start, end) for start, end in zip(path, path[1:])]
    assert not set(edges).intersection(G["CLOSED"](layout))
    compatible = sorted((wall for wall in EDGES if COMPATIBLE(wall, layout)), key=ORDER)
    fits = {wall: {other for other in compatible if COMPATIBLE(other, (wall,))} for wall in compatible}
    releases = {wall: max((i + 1 for i, edge in enumerate(edges) if edge in EDGES[wall]), default=0)
                for wall in compatible}
    census = Counter()
    counts = {}
    final_forced = {}
    for walls in combinations(compatible, 3):
        u, v, w = walls
        if v not in fits[u] or w not in fits[u] or w not in fits[v]:
            continue
        census["compatible"] += 1
        limits = sorted((releases[wall] for wall in walls), reverse=True)
        # Assign the tightest release time first. All previously assigned slots
        # satisfy every weaker release constraint.
        factors = [3 - release - index for index, release in enumerate(limits)]
        if any(factor <= 0 for factor in factors):
            census["unschedulable"] += 1
            continue
        final = key_of((*layout, *walls))
        if path[-1] not in COMPONENT(final, 9) or b not in COMPONENT(final, 1):
            census["blocked_routes"] += 1
            continue
        counts[final] = prod(factors)
        forced = next((wall for wall in walls if releases[wall] == 2), None)
        if forced is not None:
            final_forced[final] = forced[0] + G["NAME"](forced[1:])
    return counts, final_forced, census, releases


def main():
    assert not sys.flags.optimize
    history = json.loads((HERE / "frontier-vb7-c8-funnel.json").read_text("utf-8"))["history"]
    root = CELL("e1"), CELL("e9"), 0, (10, 10), ()
    for action in history:
        root = LEGAL(root)[action]
    assert root[:4] == (CELL("c8"), CELL("h4"), 1, (4, 5))
    expected, last_walls = explicit(root)
    computed, forced, census, releases = release_time_counts(root)
    assert computed == expected
    assert all(last_walls[(layout, last)] == expected[layout] for layout, last in forced.items())
    report = {"history": history, "A_steps": ["c7", "c6"], "wall_turns": 3,
              "compatible_layouts": census["compatible"],
              "unschedulable_layouts": census["unschedulable"],
              "blocked_route_layouts": census["blocked_routes"],
              "exact_positions": len(computed), "legal_orders": sum(computed.values()),
              "orders_per_position": dict(sorted(Counter(computed.values()).items())),
              "forced_last_wall_positions": len(forced),
              "nonzero_release_times": {wall[0] + G["NAME"](wall[1:]): t
                                       for wall, t in releases.items() if t}}
    path = HERE / "frontier-vb7-three-wall-schedule-check.json"
    path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in report.items() if key != "history"}, indent=2))


if __name__ == "__main__":
    main()
