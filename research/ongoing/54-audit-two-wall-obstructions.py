"""Audit the prescribed Stage 49 policy through exactly two upper walls.

Only B pawn moves and B placements affecting the strip are visited. A play
with a B lower wall and at most two B walls in total has at most one upper
wall and uses the separate Stage 49 proof.
"""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
RULES = run_path(str(HERE / "12-verify-protected-path.py"))
SLOTS, EDGES, NEIGHBORS, can_place, compatible, deleted, edge, goal_distance = (
    RULES[name] for name in (
        "SLOTS", "EDGES", "NEIGHBORS", "can_place", "compatible", "deleted",
        "edge", "goal_distance"
    )
)


def ordinary(cell, closed):
    return (dest for dest in NEIGHBORS[cell] if edge(cell, dest) not in closed)


def straight(cell):
    file, row = cell
    return {edge((file, i), (file, i + 1)) for i in range(row, 9)}


def lateral_routes(a, closed, width):
    file, row = a
    for direction in (-1, 1):
        cells = [(file + i * direction, row) for i in range(width + 1)]
        if not 1 <= cells[-1][0] <= 9:
            continue
        cross = {edge(p, q) for p, q in zip(cells, cells[1:])}
        if not (cross | straight(cells[-1])) & closed:
            yield cells


def test_repair(a, b, walls):
    current = deleted(walls)
    left = 9 - a[1]
    distance = goal_distance(b, 1, current)
    assert distance is not None and distance > left
    bypasses = list(lateral_routes(a, current, 2))
    assert bypasses
    gap = a[1] - b[1]
    if gap < 3:
        return "row_gap"
    if distance >= left + 2:
        return "spare_distance"
    tied_replies = [p for p in ordinary(b, current) if goal_distance(p, 1, current) == left]
    for _, y, z in bypasses:
        suffix = {edge(y, z)} | straight(z)
        if all(
            y[1] - reply[1] >= 3 and any(
                not EDGES[w] & suffix and can_place(w, walls, [y, reply])
                and goal_distance(reply, 1, deleted((*walls, w))) >= left + 2
                for w in SLOTS
            ) for reply in tied_replies
        ):
            return "repair"
    return "no_single_repair"


def audit(k):
    start_a, start_b = (5, 8 - k), (5, k + 1)
    cut = ("H", 4, k)
    upper_slots = tuple(
        w for w in SLOTS if any(min(p[1], q[1]) >= start_a[1] for p, q in EDGES[w])
    )
    stack = [(start_a, start_b, (cut,), (), "start", ())]
    seen = set()
    counts, examples, unresolved = Counter(), {}, []
    while stack:
        a, b, a_walls, b_walls, phase, history = stack.pop()
        state = a, b, a_walls, b_walls, phase
        if state in seen:
            continue
        seen.add(state)
        assert len(history) <= 2 * (k + 5)
        walls = (*a_walls, *b_walls)
        current = deleted(walls)
        assert a[1] - b[1] >= 2
        replies = [(p, None) for p in ordinary(b, current)]
        if len(b_walls) < 2:
            replies += [
                (b, w) for w in upper_slots if can_place(w, walls, [a, b])
            ]
        for next_b, wall in replies:
            assert next_b[1] > 1
            new_b_walls = (*b_walls, wall) if wall else b_walls
            new_layout = (*a_walls, *new_b_walls)
            closed = deleted(new_layout)
            b_action = wall if wall else next_b
            placement = None
            next_phase = "sprint"
            if phase == "start":
                if next_b == (6, k + 1):
                    placement = ("H", 6, k)
                elif wall and straight(a) & closed:
                    placement = ("H", 6, k)
                    next_phase = "first_lower"
            elif phase == "first_lower":
                if next_b == (4, k + 1):
                    placement = ("H", 2, k)
                    next_phase = "second_lower"
                elif next_b == (6, k + 1):
                    placement = ("H", 8, k)
                    next_phase = "second_lower"
            if placement:
                assert can_place(placement, new_layout, [a, next_b])
                stack.append((
                    a, next_b, (*a_walls, placement), new_b_walls,
                    next_phase, (*history, b_action, placement),
                ))
                continue
            if not straight(a) & closed:
                dest = (a[0], a[1] + 1)
            else:
                lateral = next(lateral_routes(a, closed, 1), None)
                if lateral:
                    dest = lateral[-1]
                else:
                    assert len(new_b_walls) == 2
                    outcome = test_repair(a, next_b, new_layout)
                    counts[outcome] += 1
                    example = {
                        "A": a, "B": next_b,
                        "distance": goal_distance(next_b, 1, closed),
                        "wall_layout": new_layout, "history": (*history, b_action),
                    }
                    examples.setdefault(outcome, example)
                    if outcome in ("row_gap", "no_single_repair"):
                        unresolved.append(dict(example, condition=outcome))
                    continue
            assert dest != next_b and edge(a, dest) not in closed
            if dest[1] == 9:
                counts["finishes"] += 1
            else:
                stack.append((
                    dest, next_b, a_walls, new_b_walls, "sprint", (*history, b_action, dest),
                ))
    return {"seed_gap": k, "visited_B_states": len(seen), "counts": counts, "examples": examples,
            "unresolved": unresolved}


if __name__ == "__main__":
    print(json.dumps([audit(k) for k in (1, 2)], indent=2))

