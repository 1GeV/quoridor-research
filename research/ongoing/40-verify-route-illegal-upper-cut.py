"""Audit the late loss after the Stage 39 adaptive guards and lexicographic replies."""
from pathlib import Path
from runpy import run_path
import json

HERE = Path(__file__).resolve().parent
rule = run_path(str(HERE / "12-verify-protected-path.py"))
CELL = rule["cell"]
SLOTS, EDGES, edge, deleted, compatible, can_place, movable, distances, move_prefix = (
    rule[key] for key in ("SLOTS", "EDGES", "edge", "deleted", "compatible", "can_place",
                         "movable", "distances", "move_prefix")
)
A_NEUTRAL = ("Hc6", "Hf6", "Hc7", "Vd3", "Vd5", "Vd7", "Ve3", "Ve5", "Hc8")
B_REPLIES = ("Vd1", None, "Vf7", "Ve8", "Va1", "Va3", "Va5", "Va7", "Vb1")
PAWN_ROUNDS = (("e2", "e8"), ("e3", "e7"), ("e4", "e6"), ("e5", "e4"), ("e6", "e3"))


def slot(name):
    w = name[0], ord(name[1]) - 96, int(name[2])
    assert w in SLOTS
    return w


def verify(second_guard):
    labels = tuple(zip(A_NEUTRAL, map(lambda x: x or second_guard, B_REPLIES)))
    rounds = [(slot(a), slot(b)) for a, b in labels]
    placed = []
    pawns = tuple(map(CELL, ("e1", "e9")))
    for index, (a, b) in enumerate(rounds):
        placed.append(a)
        if index >= 4:
            first = min(w for w in SLOTS if w[0] == "V" and can_place(w, placed, pawns))
            assert b == first
        placed.append(b)
    pawns, board, stocks = move_prefix(rounds + list(PAWN_ROUNDS))
    assert pawns == list(map(CELL, ("e6", "e3"))) and stocks == [1, 1]
    initial = deleted(board)
    center = {edge((5, r), (5, r + 1)) for r in range(1, 9)}
    assert not center & initial
    first_cut = slot("Hd2")
    assert can_place(first_cut, board, pawns)
    placed = tuple(board) + (first_cut,)
    closed = deleted(placed)
    assert center & closed == {edge(CELL("e2"), CELL("e3"))}
    target = slot("He7")
    route = ("e6", "e7", "e8", "e9")
    for i, (a, b) in enumerate(zip(route, route[1:])):
        route_edge = edge(CELL(a), CELL(b))
        cuts = {w for w in SLOTS if route_edge in EDGES[w] and compatible(w, placed)}
        assert cuts == ({target} if i == 1 else set())
    assert compatible(target, placed)
    pocket = set(map(CELL, ("e3", "e4", "e5", "e6", "e7", "f7")))
    after_attack = deleted((*placed, target))
    assert set(distances(CELL("e6"), after_attack)) == pocket
    assert set(distances(CELL("e7"), after_attack)) == pocket
    assert not any(y in (1, 9) for _, y in pocket)

    b_pawns = {CELL("e3")}
    reply_checks = []
    for own, nxt in zip(route, route[1:]):
        a, successor = CELL(own), CELL(nxt)
        reachable = set()
        edge_count = 0
        for b in b_pawns:
            assert a[1] - b[1] >= 3
            # In the relaxation a wall can spend a turn without removing any edges.
            for b_next in {b, *movable(b, a, closed)}:
                assert b_next[1] != 1 and successor[1] - b_next[1] >= 3
                assert successor in set(movable(a, b_next, closed))
                reachable.add(b_next)
                edge_count += 1
        reply_checks.append(edge_count)
        b_pawns = reachable
    return {"B_second_guard": second_guard, "wall_pairs": labels,
            "first_live_cut_half_turn": 2 * (len(rounds) + len(PAWN_ROUNDS)) + 1,
            "A_finish_half_turn": 2 * (len(rounds) + len(PAWN_ROUNDS)) + 7,
            "pocket_if_He7_is_played": sorted(pocket),
            "B_edges_including_virtual_waits": reply_checks,
            "legal_B_first_wall_replies": sum(can_place(w, placed, pawns) for w in SLOTS)}


if __name__ == "__main__":
    print(json.dumps([verify(w) for w in ("Ve1", "Hf1")], indent=2))
