"""Check one-wall forcing after H(d,1), V(e,1), d1, through half-turn 23."""

from collections import Counter
from functools import cache
from pathlib import Path
from runpy import run_path


common = run_path(str(Path(__file__).with_name("parallel-early-opening-cut-wall-first-check.py")))
State, place, pawn_options = (common[k] for k in ("State", "place", "pawn_options"))
CUT, REPLY = common["CUT"], common["REPLY"]
SLOTS, deleted_edges = common["SLOTS"], common["deleted_edges"]
compatible, neighbors, walk = common["compatible"], common["neighbors"], common["walk"]
distance = common["distance"]
CELLS = tuple((file, rank) for file in common["board"]["FILES"] for rank in range(1, 10))
BASE = frozenset((CUT, REPLY))
EXTRA = (("H", "b", 1), ("H", "f", 1))
LAYOUTS = (BASE, *(BASE | {wall} for wall in EXTRA))
ADJ = tuple({cell: set(neighbors(cell, blocked)) for cell in CELLS}
            for blocked in map(deleted_edges, LAYOUTS))
FIRST_PLY = 4
LAST_PLY = 23
START = (0, ("d", 1), ("e", 9), 1, LAST_PLY - FIRST_PLY + 1)


@cache
def steps(layout, current, other):
    adj = ADJ[layout]
    moves = adj[current] - {other}
    if other in adj[current]:
        behind = (chr(2 * ord(other[0]) - ord(current[0])), 2 * other[1] - current[1])
        if behind in adj[other]:
            moves.add(behind)
        else:
            moves.update(adj[other] - {current})
    return tuple(sorted(moves))


@cache
def route_cells(walls):
    blocked = deleted_edges(walls)
    goals = []
    for rank in (9, 1):
        unseen_goals = {cell for cell in CELLS if cell[1] == rank}
        reachable = set()
        while unseen_goals:
            component = {cell for cell, _ in walk(min(unseen_goals), blocked)}
            unseen_goals.difference_update(component)
            reachable.update(component)
        goals.append(frozenset(reachable))
    return tuple(goals)


def a_children(layout, a, b, remaining):
    for dest in steps(layout, a, b):
        yield layout, dest, b, 1, remaining - 1
    if layout == 0:
        for index, wall in enumerate(EXTRA, start=1):
            assert compatible(wall, BASE)
            a_routes, b_routes = route_cells(LAYOUTS[index])
            if a in a_routes and b in b_routes:
                yield index, a, b, 1, remaining - 1


def b_children(layout, a, b, remaining):
    # Include a cost-free wait as a stronger adversary move, not a Quoridor move.
    for dest in (*steps(layout, b, a), b):
        yield layout, a, dest, 0, remaining - 1


@cache
def a_wins(layout, a, b, mover, remaining):
    if a[1] == 9:
        return True
    if b[1] == 1 or remaining == 0:
        return False
    if mover == 0:
        return any(a_wins(*child) for child in a_children(layout, a, b, remaining))
    return all(a_wins(*child) for child in b_children(layout, a, b, remaining))


def replay_policy():
    pending = [START]
    visited, finishes, exits = set(), set(), set()
    while pending:
        node = pending.pop()
        if node in visited:
            continue
        visited.add(node)
        layout, a, b, mover, remaining = node
        ply = LAST_PLY + 1 - remaining
        if a[1] == 9:
            finishes.add(ply - 1)
            continue
        assert b[1] != 1 and remaining > 0
        if mover == 0:
            children = a_children(layout, a, b, remaining)
            if ply == 5:
                children = (c for c in children if c[:2] == (0, ("c", 1)))
            pending.append(next(c for c in children if a_wins(*c)))
            continue
        # Only real no-wall moves in this replay; actual walls are frontier exits.
        children = list(b_children(layout, a, b, remaining))
        assert all(a_wins(*c) for c in children)
        pending.extend(c for c in children if c[2] != b)
        reserves = (9 - bool(layout), 9)
        for wall in SLOTS:
            if compatible(wall, LAYOUTS[layout]):
                walls = LAYOUTS[layout] | {wall}
                a_routes, b_routes = route_cells(walls)
                if a in a_routes and b in b_routes:
                    exits.add(State((a, b), walls, (reserves[0], 8), 0))
    assert max(finishes) == 23
    return visited, finishes, exits


def main():
    opening = State((("e", 1), ("e", 9)), frozenset(), (10, 10), 0)
    before_d1 = place(place(opening, CUT), REPLY)
    assert pawn_options(before_d1) == {START[1]}
    assert before_d1.reserves == (9, 9) and before_d1.walls == BASE
    assert a_wins(*START)
    for child in b_children(START[0], START[1], START[2], START[-1]):
        layout, a, b, _, remaining = child
        assert ("c", 1) in steps(layout, a, b)
        assert a_wins(layout, ("c", 1), b, 1, remaining - 1)
    visited, finishes, exits = replay_policy()
    print(f"A wins without another B wall by half-turn {max(finishes)}; "
          f"{len(visited)} reachable timed nodes in the replay.")
    print(f"First B wall exits: {len(exits)} distinct exact states, "
          f"by reserves {sorted(Counter(s.reserves for s in exits).items())}.")
    after_d1 = State(START[1:3], BASE, (9, 9), 1)
    immediate = {place(after_d1, wall) for wall in SLOTS if common["route_legal"](wall, after_d1)}
    assert len(immediate) == 121 and immediate <= exits
    assert all(pawn_options(state) == {("c", 1), ("e", 1)} for state in immediate)
    print(f"Immediate first B wall exits with A=d1 and B=e9: {len(immediate)}.")

    h_b1 = place(after_d1, EXTRA[0])
    h_f1 = place(h_b1, EXTRA[1])
    for state, expected_reserves, expected_distances in (
            (h_b1, (9, 8), (11, 9)), (h_f1, (8, 8), (11, 11))):
        blocked = deleted_edges(state.walls)
        assert state.reserves == expected_reserves
        assert tuple(distance(cell, goal, blocked) for cell, goal in zip(state.pawns, (9, 1))) == expected_distances
    print("B H(b,1), A H(f,1): static distances (11,9) -> (11,11).")


if __name__ == "__main__":
    main()
