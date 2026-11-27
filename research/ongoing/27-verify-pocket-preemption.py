"""Verify the one-ply preemption of the exact-reflection pocket witness."""
from pathlib import Path
from runpy import run_path
import json

base = run_path(str(Path(__file__).with_name("26-verify-trapped-pivot.py")))
board = base["board"]
cell, move_prefix, movable, deleted, can_place, goal_distance = (
    board[n] for n in ("cell", "move_prefix", "movable", "deleted", "can_place", "goal_distance")
)


def verify():
    full = base["verify"]()
    # The final mirrored wall pair is (Hh4,Hh5), followed by contact.
    rounds = full["rounds"]
    pawns, walls, reserves = move_prefix(rounds[:-2])
    assert pawns == [cell("e4"), cell("e6")] and reserves == [1, 1]
    own, reflected = rounds[-2]
    assert own == ("H", 8, 4) and reflected == ("H", 8, 5)
    assert can_place(own, walls, pawns)
    placed = (*walls, own)
    graph = deleted(placed)
    # B uses the turn to take e5 and has an unused reserve thereafter.
    assert cell("e5") in set(movable(pawns[1], pawns[0], graph))
    alternatives = set(movable(pawns[0], cell("e5"), graph))
    assert alternatives == {cell("e3"), cell("e6")}
    path = ["d5", "d4", "d3", "d2", "d1"]
    edges = []
    reached = {(a, cell("e5")) for a in alternatives}
    for dest in map(cell, path):
        next_positions = set()
        checked = 0
        for a, b in reached:
            assert dest in set(movable(b, a, graph))
            if dest[1] == 1:
                continue
            for response in set(movable(a, dest, graph)):
                assert response[1] != 9
                checked += 1
                next_positions.add((response, dest))
        reached = next_positions
        edges.append(checked)
    assert not reached
    return {"half_turns_before_B_preempts": 2 * len(rounds[:-2]) + 1,
            "preemption_state": ["e4", "e6", "B"],
            "walls_in_place": len(placed), "reserves": [0, 1],
            "reflected_wall_loses": True, "B_winning_move": "e5",
            "A_responses": ["e3", "e6"], "B_route": path,
            "A_edges_checked_after_each_B_route_move": edges,
            "B_win_within_half_turns": 11}


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2))
