"""Check the middle-row switch certificates using the earlier rules code."""

import json
from pathlib import Path
from runpy import run_path


HERE = Path(__file__).parent
stage26 = run_path(str(HERE / "26-verify-trapped-pivot.py"))
rules = stage26["board"]
cell = rules["cell"]
can_place = rules["can_place"]
compatible = rules["compatible"]
deleted = rules["deleted"]
edge = rules["edge"]
goal_distance = rules["goal_distance"]
movable = rules["movable"]
move_prefix = rules["move_prefix"]
edges_by_slot = rules["EDGES"]
neighbors = rules["NEIGHBORS"]


def name(p):
    return f"{chr(ord('a') + p[0] - 1)}{p[1]}"


def pockets(starts, middle, closed):
    component_union = set(starts)
    queue = list(starts)
    for p in queue:
        for q in neighbors[p]:
            if q != middle and q not in component_union and edge(p, q) not in closed:
                component_union.add(q)
                queue.append(q)
    return component_union


def route_attacks(walls, route, mover_goal):
    """Return slots and pawn locations that fail the route protection test."""
    route_edges = [edge(p, q) for p, q in zip(route, route[1:])]
    attacks = []
    for wall, cuts in edges_by_slot.items():
        if not compatible(wall, walls):
            continue
        hits = [i for i, e in enumerate(route_edges) if e in cuts]
        if hits:
            after = deleted((*walls, wall))
            for i in range(max(hits) + 1):
                if goal_distance(route[i], mover_goal, after) is not None:
                    attacks.append((wall, i))
    return attacks


def check_pawn_replies(start, opponent, route, closed, mover_goal, opponent_goal):
    assert route[0] in set(movable(start, opponent, closed))
    positions = {opponent}
    reply_counts = []
    for current, target in zip(route, route[1:]):
        replies = [q for p in positions for q in set(movable(p, current, closed))]
        assert all(p[1] != opponent_goal for p in replies)
        assert all(target in set(movable(current, p, closed)) for p in replies)
        reply_counts.append(len(replies))
        positions = set(replies)
    assert route[-1][1] == mover_goal
    return reply_counts


def check_geometry(walls, pawn_locations, mover, route_names):
    closed = deleted(walls)
    start, opponent = pawn_locations[mover], pawn_locations[1 - mover]
    mover_goal, opponent_goal = ((9, 1) if mover == 0 else (1, 9))
    route = list(map(cell, route_names))
    middle = route[0]
    assert (middle[1], {start[1], opponent[1]}) == (5, {4, 6})
    assert start[0] == opponent[0] == middle[0]
    assert middle in set(movable(start, opponent, closed))
    assert edge(middle, opponent) not in closed
    pocket_cells = pockets((start, opponent), middle, closed)
    assert all(p[1] not in (1, 9) for p in pocket_cells)
    assert not (set(route) & pocket_cells)
    assert all(q in neighbors[p] and edge(p, q) not in closed
               for p, q in zip(route, route[1:]))
    length = len(route) - 1
    assert route[-1][1] == mover_goal
    assert goal_distance(middle, mover_goal, closed) == length
    opponent_distance = goal_distance(middle, opponent_goal, closed)
    assert opponent_distance is not None and length <= opponent_distance + 1
    return {
        "pockets": sorted(map(name, pocket_cells)),
        "route": route_names,
        "mover_distance": length,
        "opponent_distance": opponent_distance,
        "win_within_half_turns_from_pivot": 2 * length + 1,
        "opponent_pawn_replies_by_turn": check_pawn_replies(
            start, opponent, route, closed, mover_goal, opponent_goal
        ),
    }


def verify_reversal(rounds, last_round, b_route, a_route):
    pawns, walls, reserves = move_prefix(rounds)
    a_wall, b_wall = last_round
    assert reserves == [1, 1]
    assert can_place(a_wall, walls, pawns)
    pre_mirror = (*walls, a_wall)
    pivot = check_geometry(pre_mirror, pawns, 1, b_route)

    mirrored_pawns, fully_mirrored, remaining = move_prefix([*rounds, last_round])
    assert remaining == [0, 0] and mirrored_pawns == pawns
    assert b_wall == (a_wall[0], a_wall[1], 9 - a_wall[2])
    assert {(kind, x, 9 - y) for kind, x, y in fully_mirrored} == set(fully_mirrored)
    reply = check_geometry(fully_mirrored, pawns, 0, a_route)
    return {
        "half_turns_before_B_decision": 2 * len(rounds) + 1,
        "reserves_at_B_decision": [0, 1],
        "A_last_wall": a_wall,
        "B_if_pivot": pivot,
        "A_if_B_mirrors": reply,
    }


def verify_early_switch(rounds, a_wall, route_names):
    pawns, walls, reserves = move_prefix(rounds)
    assert reserves == [7, 7] and can_place(a_wall, walls, pawns)
    walls = (*walls, a_wall)
    geometry = check_geometry(walls, pawns, 1, route_names)
    route = list(map(cell, route_names))

    # Directly verify an actual legal A action after B enters the middle.
    attack = ("H", 3, 1)
    assert (attack, 0) in route_attacks(walls, route, 1)
    assert can_place(attack, walls, [pawns[0], route[0]])
    assert edge(route[-2], route[-1]) in edges_by_slot[attack]
    distance_after = goal_distance(route[0], 1, deleted((*walls, attack)))
    assert geometry["mover_distance"] == 5 and distance_after == 6
    return {
        "half_turns_before_B_decision": 2 * len(rounds) + 1,
        "reserves_at_B_decision": [6, 7],
        "fixed_layout": geometry,
        "legal_A_wall_immediately_after_B_pivot": attack,
        "deleted_route_edge": list(map(name, route[-2:])),
        "mover_distance_after_A_wall": distance_after,
    }


def verify():
    rounds = stage26["verify"]()["rounds"]
    left = ["e5", "d5", "d4", "d3", "d2", "d1"]
    original = verify_reversal(rounds[:-2], rounds[-2], left,
                               ["e5", "d5", "d6", "d7", "d8", "d9"])
    modified = verify_reversal(rounds[:-2], (("H", 3, 4), ("H", 3, 5)),
                               ["e5", "f5", "f4", "f3", "g3", "g2", "g1"],
                               ["e5", "f5", "f6", "f7", "g7", "g8", "g9"])
    assert modified["B_if_pivot"]["mover_distance"] == 6
    assert modified["B_if_pivot"]["opponent_distance"] == 5
    early = verify_early_switch(rounds[:8], rounds[8][0], left)
    return {"stage_27": original, "modified_last_wall_pair": modified, "early_switch": early}


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2))
