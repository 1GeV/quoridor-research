"""Verify the V(e,1) reply and legal wall transpositions through half-turn 4."""

from collections import Counter
from pathlib import Path
from runpy import run_path
from typing import NamedTuple


board = run_path(str(Path(__file__).with_name("parallel-early-opening-cut-check.py")))
CUT = board["CUT"]
SLOTS = board["SLOTS"]
A_START = board["A_START"]
B_START = board["B_START"]
compatible = board["compatible"]
deleted_edges = board["deleted_edges"]
distance = board["distance"]
matching = board["matching"]
neighbors = board["neighbors"]
walk = board["walk"]

REPLY = ("V", "e", 1)
OVERLAP = ("V", "e", 2)
TRAP = ("V", "c", 1)


class State(NamedTuple):
    pawns: tuple
    walls: frozenset
    reserves: tuple
    mover: int


def route_legal(wall, state):
    if not compatible(wall, state.walls):
        return False
    blocked = deleted_edges(state.walls | {wall})
    return all(distance(cell, goal, blocked) is not None
               for cell, goal in zip(state.pawns, (9, 1)))


def place(state, wall):
    assert wall in SLOTS and route_legal(wall, state)
    reserves = list(state.reserves)
    assert reserves[state.mover] > 0
    reserves[state.mover] -= 1
    return State(state.pawns, state.walls | {wall}, tuple(reserves), 1 - state.mover)


def pawn_options(state):
    # At the checked positions the pawn separation precludes all jumps.
    first, second = state.pawns
    assert abs(first[1] - second[1]) > 1
    return set(neighbors(state.pawns[state.mover], deleted_edges(state.walls)))


def main():
    start = State((A_START, B_START), frozenset(), (10, 10), 0)
    seed = place(start, CUT)
    assert seed.reserves == (9, 10) and seed.mover == 1
    opening_walls = {wall for wall in SLOTS if route_legal(wall, seed)}
    pawn_profiles = {wall: pawn_options(place(seed, wall)) for wall in opening_walls}
    assert len(pawn_profiles) == 124
    assert pawn_profiles[REPLY] == {("d", 1)}
    assert all(options == {("d", 1), ("f", 1)}
               for wall, options in pawn_profiles.items() if wall != REPLY)

    after_reply = place(seed, REPLY)
    assert after_reply.reserves == (9, 9) and after_reply.mover == 0
    pawn_position = after_reply._replace(pawns=(("d", 1), B_START), mover=1)
    assert pawn_options(after_reply) == {pawn_position.pawns[0]}
    assert pawn_position.reserves == (9, 9)

    geometric = {wall for wall in SLOTS if compatible(wall, after_reply.walls)}
    assert geometric == opening_walls - {REPLY, OVERLAP}
    legal = {wall for wall in SLOTS if route_legal(wall, after_reply)}
    assert len(legal) == 121 and legal == geometric - {TRAP}
    assert distance(A_START, 9, deleted_edges(after_reply.walls | {TRAP})) is None

    preserved = [pair for pair in matching(opening_walls) if set(pair) <= legal]
    assert len(preserved) == 59
    added = [(('V', 'a', rank), ('V', 'g', 1)) for rank in (1, 2)]
    pairs = preserved + added
    occurrences = Counter(wall for pair in pairs for wall in pair)
    assert set(occurrences) == legal
    assert occurrences[("V", "g", 1)] == 2 and max(occurrences.values()) == 2

    common_positions = set()
    for first, second in pairs:
        forward = place(place(after_reply, first), second)
        backward = place(place(after_reply, second), first)
        assert forward == backward
        assert forward.reserves == (8, 8) and forward.mover == 0
        assert forward.pawns == (A_START, B_START)
        assert sum(1 for _ in walk(A_START, deleted_edges(forward.walls))) == 81
        common_positions.add(forward)
    assert len(common_positions) == 61
    print("V(e,1) is the unique B wall reply leaving just one A pawn move: d1.")
    print("122 compatible A walls; 121 route-legal; V(c,1) traps A.")
    print("61 distinct common states, all connected, A to move with reserves (8,8).")
    print("The pawn state has B to move with reserves (9,9).")


if __name__ == "__main__":
    main()
