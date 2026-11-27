"""Enumerate Stage 53 strip geometry independently of pawn reachability."""
from itertools import product
from pathlib import Path
from runpy import run_path
import json

rules = run_path(str(Path(__file__).with_name("11-verify-two-sided-delay.py")))
SLOTS, EDGES, compatible, deleted, edge = (
    rules[k] for k in ("SLOTS", "EDGES", "compatible", "deleted", "edge")
)


def straight_open(closed, column, row):
    return all(edge((column, r), (column, r + 1)) not in closed for r in range(row, 9))


def bypass_open(closed, column, row, side, length):
    points = [(column + side * step, row) for step in range(length + 1)]
    return all(edge(a, b) not in closed for a, b in zip(points, points[1:])) and straight_open(
        closed, points[-1][0], row
    )


def check(first_row):
    lower_wall = ("H", 4, 8 - first_row)
    upper_walls = [
        slot for slot in SLOTS if compatible(slot, (lower_wall,))
        and any(a[1] >= first_row and b[1] >= first_row for a, b in EDGES[slot])
    ]
    stats = {}
    for mode in ("on_file", "sidestepped"):
        considered = obstructed = 0
        for first, second in product(upper_walls, repeat=2):
            if not compatible(second, (lower_wall, first)):
                continue
            closed_before = deleted((lower_wall, first))
            closed_after = deleted((lower_wall, first, second))
            for row in range(first_row, 9):
                for column in ((5,) if mode == "on_file" else (4, 6)):
                    if mode == "sidestepped":
                        side = column - 5
                        # A first sidestepped from e at, or below, its current row.
                        if not any(
                            not straight_open(closed_before, 5, leave_row)
                            and bypass_open(closed_before, 5, leave_row, side, 1)
                            for leave_row in range(first_row, row + 1)
                        ):
                            continue
                    considered += 1
                    if straight_open(closed_after, column, row) or any(
                        bypass_open(closed_after, column, row, side, 1) for side in (-1, 1)
                    ):
                        continue
                    obstructed += 1
                    if not any(bypass_open(closed_after, column, row, side, 2) for side in (-1, 1)):
                        raise AssertionError((first_row, mode, first, second, column, row))
        stats[mode] = {"examined": considered, "obstructions": obstructed}
    return stats


if __name__ == "__main__":
    print(json.dumps({row: check(row) for row in (6, 7)}, indent=2))
