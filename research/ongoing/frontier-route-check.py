"""Check a fixed pawn route against a projection of all defending wall placements."""
from collections import deque
import json
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
rules = run_path(str(HERE / "11-verify-two-sided-delay.py"))
SLOTS, EDGES, NEIGHBORS, compatible, deleted, edge = (
    rules[key] for key in ("SLOTS", "EDGES", "NEIGHBORS", "compatible", "deleted", "edge")
)
board = run_path(str(HERE / "12-verify-protected-path.py"))
can_place, movable, cell, goal_distance = (
    board[key] for key in ("can_place", "movable", "cell", "goal_distance")
)


def square(point):
    return chr(96 + point[0]) + str(point[1])


def wall_name(wall):
    return wall[0] + square(wall[1:])


def projected_b_pawns(pawn, runner, closed, possibly_closed):
    """Include all real moves when hidden walls delete a subset of possibly_closed."""
    for adjacent in NEIGHBORS[pawn]:
        if edge(pawn, adjacent) in closed:
            continue
        if adjacent != runner:
            yield adjacent
            continue
        dx, dy = runner[0] - pawn[0], runner[1] - pawn[1]
        straight = runner[0] + dx, runner[1] + dy
        straight_open = straight in NEIGHBORS[runner] and edge(runner, straight) not in closed
        if straight_open:
            yield straight
        if not straight_open or edge(runner, straight) in possibly_closed:
            for side in NEIGHBORS[runner]:
                if side != pawn and side != straight and edge(runner, side) not in closed:
                    yield side


def check(layout, route, defender, reserve, defender_first=True):
    """Return a bounded win or obligations from the conservative wall projection.

    A follows the route by ordinary steps. At a cut, report the obligation
    rather than silently treating the cut as covered. After hidden placements,
    the cut list can contain a wall legal on the baseline but illegal on all
    represented boards.
    """
    if any(wall not in SLOTS or not compatible(wall, layout[:i]) for i, wall in enumerate(layout)):
        raise ValueError("Expected a compatible layout")
    closed = deleted(layout)
    if len(route) < 2 or len(set(route)) != len(route) or route[-1][1] != 9:
        raise ValueError("Expected a simple route to row 9")
    if any(point[1] == 9 for point in route[:-1]):
        raise ValueError("Route already reached the goal")
    if (defender not in NEIGHBORS or defender == route[0] or defender[1] == 1
            or type(reserve) is not int or reserve not in range(11)):
        raise ValueError("Expected a nonterminal state")
    if goal_distance(defender, 1, closed) is None:
        raise ValueError("Defender has no route to goal")
    for a, b in zip(route, route[1:]):
        if a not in NEIGHBORS or b not in NEIGHBORS[a] or edge(a, b) in closed:
            raise ValueError("Route includes a closed edge")

    slots = tuple(wall for wall in SLOTS if compatible(wall, layout))
    steps = [edge(a, b) for a, b in zip(route, route[1:])]
    suffix = [set(steps[i:]) for i in range(len(steps))]
    preserving = [tuple(w for w in slots if edges.isdisjoint(EDGES[w])) for edges in suffix]
    cutting = [tuple(w for w in slots if not edges.isdisjoint(EDGES[w])) for edges in suffix]
    unions = [set().union(*(EDGES[w] for w in walls)) for walls in preserving]
    entry_cuts = [wall_name(w) for w in cutting[0] if can_place(w, layout, (route[0], defender))]
    entry_merged = sum(can_place(w, layout, (route[0], defender)) for w in preserving[0])

    root = (0, defender, reserve, defender_first)
    todo, seen = deque([root]), {root}
    bad_pawn, cuts, failed_occupancy = [], [], []
    merged, no_wall_states, zero_stock_merges = 0, 0, 0
    while todo:
        i, pawn, remaining, b_turn = todo.popleft()
        runner = route[i]
        if not b_turn:
            if route[i + 1] == pawn:
                failed_occupancy.append([i, square(pawn), remaining])
                continue
            next_states = [] if i + 1 == len(steps) else [(i + 1, pawn, remaining, True)]
        else:
            hidden = reserve - remaining
            may_be_closed = unions[i] if hidden else ()
            destinations = set(projected_b_pawns(pawn, runner, closed, may_be_closed))
            for goal in sorted(p for p in destinations if p[1] == 1):
                bad_pawn.append([i, square(pawn), remaining, square(goal)])
            next_states = [(i, p, remaining, False) for p in sorted(destinations) if p[1] != 1]
            if remaining > 0:
                if len(preserving[i]) > hidden:
                    next_states.append((i, pawn, remaining - 1, False))
                    merged += 1
                cuts.extend([i, square(pawn), remaining, wall_name(w), hidden]
                            for w in cutting[i] if can_place(w, layout, (runner, pawn)))
            else:
                no_wall_states += 1
                zero_stock_merges += sum(child[1] == pawn for child in next_states)
        for child in next_states:
            if child not in seen:
                seen.add(child)
                todo.append(child)
    passes = not (bad_pawn or cuts or failed_occupancy)
    return {
        "status": "A wins" if passes else "unknown",
        "half_turn_bound": 2 * len(steps) - int(not defender_first) if passes else None,
        "entry_legal_wall_count": entry_merged + len(entry_cuts) if defender_first else 0,
        "entry_route_preserving_walls": entry_merged if defender_first else 0,
        "entry_route_cutting_walls": entry_cuts if defender_first else [],
        "projected_positions": len(seen),
        "merged_wall_branches": merged,
        "zero_stock_defender_turns": no_wall_states,
        "zero_stock_passes": zero_stock_merges,
        "opponent_goal_replies": sorted(bad_pawn),
        "cut_obligations": sorted(cuts),
        "occupied_route_steps": sorted(failed_occupancy),
    }


def run():
    def file_route(first):
        return [(5, row) for row in range(first, 10)]

    seed = check((("H", 4, 1),), file_route(6), cell("e3"), 10)
    assert seed["entry_legal_wall_count"] == 124
    assert seed["entry_route_preserving_walls"] == 118
    assert sorted(seed["entry_route_cutting_walls"]) == [
        "Hd6", "Hd7", "Hd8", "He6", "He7", "He8"
    ]
    assert seed["status"] == "unknown"
    b = cell("e3")
    for a, next_b in zip(file_route(6), map(cell, ("e2", "f2", "f1"))):
        assert next_b in set(movable(b, a, deleted((("H", 4, 1),))))
        b = next_b
    assert any(pawn == "f2" and goal == "f1" for _, pawn, _, goal in seed["opponent_goal_replies"])

    prior = (("H", 3, 1),)
    hidden_wall = ("V", 5, 2)
    assert can_place(hidden_wall, prior, (cell("e1"), cell("d2")))
    without = set(movable(cell("d2"), cell("e2"), deleted(prior)))
    with_hidden = set(movable(cell("d2"), cell("e2"), deleted((*prior, hidden_wall))))
    assert cell("e1") not in without and cell("f2") in without
    assert cell("e1") in with_hidden and cell("f2") not in with_hidden
    jump = check(prior, file_route(1), cell("d2"), 1)
    assert [1, "d2", 0, "e1"] in jump["opponent_goal_replies"]
    assert jump["zero_stock_defender_turns"] > 0 and jump["zero_stock_passes"] == 0
    assert jump["status"] == "unknown"

    positive = check((("V", 4, 8), ("V", 5, 8)), file_route(8), cell("e3"), 9)
    assert positive["entry_legal_wall_count"] == 122
    assert positive["entry_route_preserving_walls"] == 122
    assert positive["status"] == "A wins" and positive["half_turn_bound"] == 2
    def summary(report):
        keys = ("cut_obligations", "occupied_route_steps", "opponent_goal_replies")
        return {key: len(value) if key in keys else value for key, value in report.items()}
    return {"stage_48_gap_1": summary(seed), "hidden_wall_diagonal": summary(jump),
            "verified_diagonal_reply": [1, "d2", 0, "e1"], "positive_route": summary(positive)}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
