"""Audit the Stage 56 sprint after one wall changes the upper graph."""
from functools import cache, lru_cache
import json
from pathlib import Path
from random import Random
from runpy import run_path

ROOT = Path(__file__).resolve().parent
ROOF = run_path(str(ROOT / "56-verify-third-roof-wall-race.py"))
RULES = ROOF["RULES"]
SLOTS, EDGES, NEIGHBORS = (RULES[k] for k in ("SLOTS", "EDGES", "NEIGHBORS"))
edge, compatible = RULES["edge"], RULES["compatible"]
cell, describe = ROOF["cell"], ROOF["describe"]
START = cell("g7")
UPPER = frozenset((file, row) for file in range(1, 10) for row in range(7, 10))
OUTSIDE = (0, 0)
GOAL = frozenset(p for p in UPPER if p[1] == 9)
INITIAL = (ROOF["a_wall"], *ROOF["north_walls"], ("H", 2, 2))
BASE_CLOSED = frozenset(ROOF["deleted"](INITIAL))


def upper_moves(a, b, closed):
    """Return only pawn actions guaranteed by the induced upper graph."""
    for q in NEIGHBORS[a]:
        if q not in UPPER or edge(a, q) in closed:
            continue
        if q != b:
            yield q
            continue
        dx, dy = q[0] - a[0], q[1] - a[1]
        straight = q[0] + dx, q[1] + dy
        if straight in NEIGHBORS[q]:
            if straight not in UPPER:
                # An unknown lower edge controls whether diagonal moves exist.
                continue
            if edge(q, straight) not in closed:
                yield straight
                continue
        for side in NEIGHBORS[q]:
            if side in UPPER and side != a and side != straight and edge(q, side) not in closed:
                yield side


def possible_b(a):
    return [OUTSIDE, *sorted(UPPER - {a})]


def occupy(b):
    return b if b in UPPER else OUTSIDE


@lru_cache(maxsize=80_000)
def defender_replies(a, b, closed):
    """Overapproximate B's pawn moves and graph-preserving walls."""
    replies = {b}
    for q in NEIGHBORS[b]:
        if edge(b, q) in closed:
            continue
        if q != a:
            replies.add(q)
            continue
        dx, dy = a[0] - b[0], a[1] - b[1]
        straight = a[0] + dx, a[1] + dy
        if straight in NEIGHBORS[a] and edge(a, straight) not in closed:
            replies.add(straight)
            if straight in UPPER:
                continue
            # A lower wall may independently remove this straight landing.
        for side in NEIGHBORS[a]:
            if side != b and side != straight and edge(a, side) not in closed:
                replies.add(side)
    return frozenset(replies)


def base_step(a, b):
    if a == START:
        return cell("f8") if b == cell("g8") else cell("g8")
    if a[0] <= 3:
        return min(q for q in upper_moves(a, b, BASE_CLOSED) if q in GOAL)
    west = (a[0] - 1, 8)
    return (a[0] - 2, 8) if b == west else west


@cache
def robust_ranks(closed):
    # The checked policy admits every distinct upper-square occupancy at each
    # rank, even an occupancy the defender could never actually reach.
    ranks = {p: 0 for p in GOAL}
    for steps in range(1, len(UPPER) + 1):
        reached = {
            a for a in UPPER - ranks.keys()
            if all(
                any(q in ranks for q in upper_moves(a, b, closed))
                for b in possible_b(a)
            )
        }
        if not reached:
            break
        ranks.update((a, steps) for a in reached)
    return ranks


def wall_name(wall):
    orientation, file, row = wall
    return f"{orientation}({chr(96 + file)},{row})"


def audit_projection(attacks):
    engine_moves = ROOF["movable"]
    geometry = Random(61)
    checks = 0
    a_cells = sorted(UPPER - GOAL)
    for attack in (None, *attacks):
        layout = INITIAL if attack is None else (*INITIAL, attack)
        projected = frozenset(ROOF["deleted"](layout))
        for a in a_cells:
            for b in NEIGHBORS:
                if a == b:
                    continue
                assert set(upper_moves(a, occupy(b), projected)) <= set(engine_moves(a, b, projected))
                assert set(engine_moves(b, a, projected)) <= defender_replies(a, b, projected)
                checks += 1
        lower = [w for w in SLOTS if compatible(w, layout) and
                 all(p not in UPPER or q not in UPPER for p, q in EDGES[w])]
        for _ in range(128):
            more = list(layout)
            for w in geometry.sample(lower, k=4):
                if compatible(w, more):
                    more.append(w)
            actual = frozenset(ROOF["deleted"](more))
            a = geometry.choice(a_cells)
            b = geometry.choice(NEIGHBORS[a])
            assert set(upper_moves(a, occupy(b), projected)) <= set(engine_moves(a, b, actual))
            assert set(engine_moves(b, a, actual)) <= defender_replies(a, b, projected)
            checks += 1
    return checks


@lru_cache(maxsize=80_000)
def recover(a, b, closed, steps):
    if a in GOAL:
        return True
    if not steps:
        return False
    # Use the universal occupancy rank before expanding correlated replies.
    if robust_ranks(closed).get(a, len(UPPER) + 1) <= steps:
        return True
    for q in upper_moves(a, occupy(b), closed):
        if q in GOAL:
            return True
        if steps > 1 and all(recover(q, nxt, closed, steps - 1)
                             for nxt in defender_replies(q, b, closed)):
            return True
    return False


def audit_sprint(attacks, maximum_b_start_row):
    real_checkpoints = {
        (START, b) for b in NEIGHBORS if b != START and 1 < b[1] <= maximum_b_start_row
    }
    recoveries = []
    for elapsed in range(1, 7):
        pre_wall = {}
        for a, b in real_checkpoints:
            q = base_step(a, occupy(b))
            assert q in set(upper_moves(a, occupy(b), BASE_CLOSED))
            if q not in GOAL:
                pre_wall.setdefault(q, set()).add(b)
        if not pre_wall:
            break
        real_checkpoints = {
            (a, nxt) for a, cells in pre_wall.items() for b in cells
            for nxt in defender_replies(a, b, BASE_CLOSED)
            if nxt[1] > 1
        }
        for a in sorted(pre_wall):
            assert a[1] == 8
            remaining = 6 - elapsed
            admitted, correlated, deferred = [], [], []
            for wall in attacks:
                closed = BASE_CLOSED | EDGES[wall]
                ranks = robust_ranks(closed)
                name = wall_name(wall)
                if ranks.get(a, len(UPPER) + 1) <= remaining + 1:
                    admitted.append(name)
                else:
                    # Preserve B's actual square at the wall turn and every
                    # later projected pawn transition, including jumps.
                    unchecked = [
                        describe(b) for b in sorted(pre_wall[a])
                        if not recover(a, b, closed, remaining + 1)
                    ]
                    if unchecked:
                        deferred.append({"wall": name, "unchecked_defender_cells": unchecked})
                    else:
                        correlated.append(name)
            recoveries.append({
                "A_sprint_moves_already_used": elapsed,
                "A_cell": describe(a),
                "remaining_A_turns_with_one_wall_reply": remaining + 1,
                "verified_for_every_defender_cell": admitted,
                "verified_with_correlated_defender_moves": correlated,
                "requires_additional_analysis": deferred,
            })
    assert not pre_wall
    return {
        "maximum_b_start_row": maximum_b_start_row,
        "sprint_checkpoints": len(recoveries),
        "wall_checkpoint_pairs": len(attacks) * len(recoveries),
        "universal_recoveries": sum(len(row["verified_for_every_defender_cell"]) for row in recoveries),
        "additional_correlated_recoveries": sum(len(row["verified_with_correlated_defender_moves"])
                                                 for row in recoveries),
        "unresolved_wall_checkpoint_pairs": sum(len(row["requires_additional_analysis"])
                                                 for row in recoveries),
        "checkpoints": recoveries,
    }


def audit_adaptive_sprint(attacks):
    """Find a policy that anticipates a wall from a specified set."""
    starts = [p for p in NEIGHBORS if 1 < p[1] <= 6]
    attacked = {w: BASE_CLOSED | EDGES[w] for w in attacks}

    def supports(walls):
        @cache
        def choose(a, b, steps):
            if not steps:
                return None
            for q in sorted(upper_moves(a, occupy(b), BASE_CLOSED)):
                if q in GOAL:
                    return q
                # After using one move A has (steps - 1) normal moves left.
                # B's wall adds one more recovery move.
                if not all(recover(q, b, attacked[w], steps) for w in walls):
                    continue
                if all(choose(q, nxt, steps - 1) is not None
                       for nxt in defender_replies(q, b, BASE_CLOSED) if nxt[1] > 1):
                    return q
            return None

        result = all(choose(START, b, 6) is not None for b in starts)
        choose.cache_clear()
        return result

    individually_supported = [w for w in attacks if supports((w,))]
    jointly_supported = []
    for wall in individually_supported:
        if supports((*jointly_supported, wall)):
            jointly_supported.append(wall)
    return {
        "defender_start_cells": len(starts),
        "individually_supported": [wall_name(w) for w in individually_supported],
        "one_policy_accepts": [wall_name(w) for w in jointly_supported],
        "outside_joint_policy": [wall_name(w) for w in attacks if w not in jointly_supported],
    }


def audit_corridor(attacks):
    b8, b9, c8, c9, d9 = map(cell, ("b8", "b9", "c8", "c9", "d9"))
    west_edge = edge(b8, c8)
    north_west_edge = edge(b9, c9)
    corridor = {edge((x, 8), (x + 1, 8)) for x in range(3, 7)} | {
        edge(b8, b9), edge(c8, c9), edge(c9, d9),
    }
    assert not BASE_CLOSED & (corridor | {west_edge, north_west_edge})
    safe = [w for w in attacks if not EDGES[w] & corridor]
    # A wall that deletes the row-9 edge also deletes the row-8 edge. If B
    # reaches b9 after A's jump to b8, B moved a pawn, so both are still open.
    assert all(west_edge in EDGES[w] for w in SLOTS if north_west_edge in EDGES[w])
    all_edges = {edge(p, q) for p in NEIGHBORS for q in NEIGHBORS[p]}

    move_count = 0
    for west_open in (False, True):
        required = corridor | ({west_edge, north_west_edge} if west_open else set())
        # The selected moves only require these edges. A's diagonal through
        # c8 also checks whether the one possible straight jump is available.
        for a in [(x, 8) for x in range(2, 8)]:
            for b in NEIGHBORS:
                if a == b or (a == b8 and b == b9 and not west_open):
                    continue
                if a == b8:
                    q = c9 if b == b9 else b9
                elif a == c8:
                    q = d9 if b == c9 else c9
                else:
                    west = (a[0] - 1, 8)
                    q = west if b != west else (a[0] - 2, 8)
                    if q == b8 and not west_open:
                        q = c9
                assert q in set(ROOF["movable"](a, b, all_edges - required))
                old_rank = max(1, a[0] - 2)
                new_rank = 0 if q[1] == 9 else max(1, q[0] - 2)
                assert new_rank < old_rank
                move_count += 1
    return {
        "preserving_wall_placements": [wall_name(w) for w in safe],
        "attacking_placements": [wall_name(w) for w in attacks if w not in safe],
        "local_move_checks": move_count,
    }


def audit_distance_six_obstruction():
    preparation = [
        (("H", 2, 2), "d4"),
        (("H", 6, 2), "c4"),
        (("V", 1, 3), "c5"),
    ]
    prefix = [*ROOF["prefix"], *preparation]
    (a, b), walls, stocks = ROOF["move_prefix"](prefix)
    assert (a, b, stocks) == (START, cell("c5"), [6, 7])
    assert ROOF["goal_distance"](b, 1, ROOF["deleted"](walls)) == 6
    attack = ("H", 2, 8)
    closed = ROOF["deleted"]((*walls, attack))
    engine_moves = ROOF["movable"]
    a_locations = set(engine_moves(a, b, ROOF["deleted"](walls)))
    assert all(ROOF["can_place"](attack, walls, [p, b]) for p in a_locations)
    counts = [len(a_locations)]
    route = ("c5", "b5", "a5", "a4", "a3", "a2", "a1")
    for p, q in zip(map(cell, route), map(cell, route[1:])):
        a_locations = {nxt for loc in a_locations for nxt in engine_moves(loc, p, closed)}
        assert a_locations and all(loc[1] < 9 for loc in a_locations)
        assert all(q in set(engine_moves(p, loc, closed)) for loc in a_locations)
        counts.append(len(a_locations))
    return {
        "half_turn_at_sprint_start": 2 * len(prefix),
        "B_ordinary_distance_at_sprint_start": 6,
        "B_first_reply": wall_name(attack),
        "B_pawn_route_after_wall": route,
        "A_distinct_pawn_locations_after_each_move": counts,
        "B_wins_after_half_turn": 2 * len(prefix) + 2 * len(route),
    }


def audit():
    attacks = [
        w for w in SLOTS
        if compatible(w, INITIAL) and any(p in UPPER and q in UPPER for p, q in EDGES[w])
    ]
    return {
        "initial_compatible_upper_wall_count": len(attacks),
        "pawn_configuration_projection_checks": audit_projection(attacks),
        "any_initial_defender_row": audit_sprint(attacks, 9),
        "prepared_sprint_defender_row_at_most_six": audit_sprint(attacks, 6),
        "adaptive_sprint_after_preparation": audit_adaptive_sprint(attacks),
        "six_move_corridor": audit_corridor(attacks),
        "distance_six_obstruction": audit_distance_six_obstruction(),
    }


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))
