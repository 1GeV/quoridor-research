"""Check uniform upper sprint ranks and their preparation tables."""

from collections import Counter
import json
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
S60 = run_path(str(HERE / "60-verify-all-initial-lower-replies.py"))
S59 = S60["PROBE"]
S56 = S59["ROOF"]
RULES = S59["RULES"]
cells = tuple(sorted(RULES["NEIGHBORS"]))


def entry():
    (a, b), initial, stocks = S56["move_prefix"](S56["prefix"])
    assert (S56["describe"](a), S56["describe"](b), stocks) == ("g7", "d3", [9, 7])
    start_wall = S59["start_wall"]
    assert S56["can_place"](start_wall, initial, (a, b))
    return a, b, (*initial, start_wall)


def upper_replies(a, b, initial):
    for wall in RULES["SLOTS"]:
        if any(min(p[1], q[1]) >= 7 for p, q in RULES["EDGES"][wall]):
            if S56["can_place"](wall, initial, (a, b)):
                yield wall


def upper_ranks(closed):
    upper = tuple(p for p in cells if p[1] in (7, 8))
    moves = {
        a: [set(S56["movable"](a, b, closed)) for b in cells if a != b]
        for a in upper
    }
    rank = {p: 0 for p in cells if p[1] == 9}
    while True:
        next_cells = [a for a in upper if a not in rank
                      and all(ranks_reached.intersection(rank) for ranks_reached in moves[a])]
        if not next_cells:
            return rank
        next_rank = 1 + max(rank.values())
        rank.update((a, next_rank) for a in next_cells)


def augmented_routes(layout, candidates, a):
    all_walls = list(layout)
    for candidate in candidates:
        if not S59["compatible"](candidate, all_walls):
            return False
        all_walls.append(candidate)
    closed = S56["deleted"](all_walls)
    return (
        S56["goal_distance"](a, 9, closed) is not None
        and all(S56["goal_distance"](b, 1, closed) is not None for b in cells if b[1] <= 6)
    )


def check():
    a, b, initial = entry()
    candidates = tuple(S59[key] for key in ("center", "east_end", "west_gate"))
    records = []
    for wall in upper_replies(a, b, initial):
        layout = (*initial, wall)
        rank = upper_ranks(S56["deleted"](layout))
        assert S56["goal_distance"](b, 1, S56["deleted"](layout)) == 4
        result = {
            "B_wall": wall,
            "g7_rank": rank.get(a),
            "rank_cells": {S56["describe"](p): r for p, r in sorted(rank.items())},
        }
        if rank.get(a) == 6:
            assert augmented_routes(layout, candidates, a)
            result["preparation"] = S59["construct_table"](
                a, b, layout, candidates, connected=False
            )
            assert result["preparation"]["audit"]["longest_preparation"] <= 3
        records.append(result)
    assert Counter(r["g7_rank"] for r in records) == {6: 25, 8: 1, None: 5}
    assert {r["B_wall"] for r in records if r["g7_rank"] is None} == {
        ("H", 1, 8), *(("V", x, 7) for x in range(3, 7)),
    }
    assert [r["B_wall"] for r in records if r["g7_rank"] == 8] == [("H", 2, 8)]
    return {"upper_replies": len(records), "records": records}


if __name__ == "__main__":
    print(json.dumps(check(), indent=2))
