"""Check protected routes and their standard-opening reachability."""
from pathlib import Path
from runpy import run_path
import json

rules = run_path(str(Path(__file__).with_name("11-verify-two-sided-delay.py")))
SLOTS, EDGES, NEIGHBORS = (rules[name] for name in ("SLOTS", "EDGES", "NEIGHBORS"))
compatible, deleted, edge = (rules[name] for name in ("compatible", "deleted", "edge"))


def distances(start, closed):
    distance, queue = {start: 0}, [start]
    for p in queue:
        for q in NEIGHBORS[p]:
            if q not in distance and edge(p, q) not in closed:
                distance[q] = distance[p] + 1
                queue.append(q)
    return distance


def movable(p, opposed, closed):
    for q in NEIGHBORS[p]:
        if edge(p, q) in closed:
            continue
        if q != opposed:
            yield q
            continue
        dx, dy = q[0] - p[0], q[1] - p[1]
        straight = (q[0] + dx, q[1] + dy)
        if straight in NEIGHBORS[q] and edge(q, straight) not in closed:
            yield straight
        else:
            for side in NEIGHBORS[q]:
                if side != p and side != straight and edge(q, side) not in closed:
                    yield side


def goal_distance(start, row, closed):
    return min((d for p, d in distances(start, closed).items() if p[1] == row), default=None)


def can_place(w, walls, pawns):
    if not compatible(w, walls):
        return False
    after = deleted((*walls, w))
    return all(goal_distance(p, goal, after) is not None for p, goal in zip(pawns, (9, 1)))


def move_prefix(rounds):
    pawns, walls, inventory = [(5, 1), (5, 9)], [], [10, 10]
    for pair in rounds:
        for player, action in enumerate(pair):
            if isinstance(action, tuple):
                assert inventory[player] > 0
                assert can_place(action, walls, pawns), (action, tuple(pawns))
                walls.append(action)
                inventory[player] -= 1
            else:
                p = cell(action)
                assert p in set(movable(pawns[player], pawns[player ^ 1], deleted(walls)))
                assert p[1] != (9 if player == 0 else 1)
                pawns[player] = p
    return pawns, walls, inventory


def cell(s):
    return ord(s[0]) - ord("a") + 1, int(s[1])


def inspect(rounds, targets):
    pawns, walls, inventory = move_prefix(rounds)
    path = tuple(map(cell, targets))
    assert path[0] == pawns[0] and path[-1][1] == 9
    closed = deleted(walls)
    opponent_cone = distances(pawns[1], closed)
    assert all(p[1] != 9 and q in NEIGHBORS[p] and edge(p, q) not in closed
               for p, q in zip(path, path[1:]))
    steps = len(path) - 1
    assert all(opp is None or opp > i + 1
               for i, opp in enumerate(opponent_cone.get(p) for p in path[:-1]))
    deadline = goal_distance(pawns[1], 1, closed)
    assert deadline is not None and deadline >= steps
    guarded, incompatible = [], []
    for w in SLOTS:
        hits = [j for j in range(steps) if edge(path[j], path[j + 1]) in EDGES[w]]
        if not hits:
            continue
        name = f"{w[0]}({chr(ord('a') + w[1] - 1)},{w[2]})"
        if not compatible(w, walls):
            incompatible.append(name)
            continue
        after = deleted((*walls, w))
        assert all(goal_distance(p, 9, after) is None for p in path[:max(hits) + 1]), w
        guarded.append(name)
    return {
        "prefix_half_turns": 2 * len(rounds),
        "A_route": targets,
        "B_cell": pawns[1],
        "reserves": inventory,
        "earliest_B_turns_without_contact": deadline,
        "geometrically_incompatible_attacks": incompatible,
        "attacks_forbidden_by_route_legality": guarded,
        "A_forced_win_within_half_turns": 2 * steps - 1,
    }


def first_position_shortcut_counterexample():
    pawns, walls, inventory = move_prefix([
        ("d1", "f9"), ("d2", "g9"), ("d3", "h9"), ("d4", "i9"), ("d5", "i8"),
        ("d6", "i7"), ("d7", ("V", 3, 7)), (("V", 4, 6), ("H", 3, 6)),
    ])
    candidate = ("H", 4, 7)
    route = tuple(map(cell, ("d7", "d8", "e8", "e7", "f7", "f8", "f9")))
    assert route[0] == pawns[0]
    assert all(q in NEIGHBORS[p] and edge(p, q) not in deleted(walls) for p, q in zip(route, route[1:]))
    cut = [j for j, (p, q) in enumerate(zip(route, route[1:])) if edge(p, q) in EDGES[candidate]]
    assert cut == [0, 2] and inventory[1] > 0
    assert goal_distance(pawns[0], 9, deleted((*walls, candidate))) is None
    assert route[1] in set(movable(pawns[0], pawns[1], deleted(walls)))
    assert can_place(candidate, walls, [route[1], pawns[1]])
    return {"prefix_half_turns": 16, "attacking_wall": "H(d,7)", "cut_edge_indices": cut,
            "legal_before_A_steps": False, "legal_after_A_steps_to_d8": True}


if __name__ == "__main__":
    overlap = [
        (("H", 3, 7), ("H", 6, 7)), (("H", 3, 8), ("H", 6, 8)),
        ("e2", "f9"), ("e3", "g9"), ("e4", "h9"), ("e5", "h8"), ("e6", "h7"), ("e7", "i7"),
    ]
    cut = [
        ("d1", "e8"), ("c1", "e7"), ("b1", "e8"), ("a1", "e7"), ("a2", "e8"),
        ("a3", "e7"), ("a4", "e8"), ("a5", "e7"), ("a6", "e8"),
        ("a7", ("V", 2, 1)), (("V", 2, 3), ("V", 2, 5)), (("V", 2, 7), ("V", 3, 8)),
        (("H", 2, 8), ("V", 1, 6)), (("V", 1, 8), "e7"),
    ]
    print(json.dumps({
        "overlap_example": inspect(overlap, ("e7", "e8", "e9")),
        "route_legality_example": inspect(cut, ("a7", "a8", "a9")),
        "first_position_shortcut_counterexample": first_position_shortcut_counterexample(),
    }, indent=2))
