"""Verify the static inputs to the stock-sensitive B clock at the seam exit."""
from collections import deque
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
SEAM = run_path(str(HERE / "100-verify-d5-seam-transfer.py"))
AUDIT = SEAM["AUDIT"]
LOAD = AUDIT["BASE"]["LOAD"]
RULES = SEAM["RULES"]
NEIGHBORS, CELL, EDGE = (SEAM[k] for k in ("NEIGHBORS", "CELL", "EDGE"))


def distances(start, layout):
    blocked = RULES["closed"](layout)
    depth = {start: 0}
    pending = deque([start])
    while pending:
        at = pending.popleft()
        for neighbor in NEIGHBORS[at]:
            if neighbor not in depth and EDGE(at, neighbor) not in blocked:
                depth[neighbor] = depth[at] + 1
                pending.append(neighbor)
    return depth


def main():
    assert not sys.flags.optimize
    seam = LOAD("100-d5-seam-transfer-check.json")
    repair = SEAM["REPLAY"](seam["history_before_A_repair"] + ["Vd3"])
    layout = repair[4]
    closed = RULES["closed"](layout)
    reference_dist = distances(repair[1], layout)
    assert min(d for p, d in reference_dist.items() if p[1] == 1) == 18
    assert min(d for p, d in reference_dist.items() if p[0] == 1 and p[1] >= 7) == 12

    # Check the wall staircases used in the hand proof.
    assert all(EDGE((x, 3), (x, 2)) in closed for x in range(2, 10))
    assert all(EDGE((1, y), (2, y)) in closed for y in range(3, 7))
    east = {(x, y) for x in range(4, 10) for y in range(3, 9)}
    west = {(x, y) for x in range(1, 4) for y in range(3, 9)}
    crossing = {(p, q) for p in east for q in NEIGHBORS[p]
                if q in west and EDGE(p, q) not in closed}
    assert crossing == {(CELL("d3"), CELL("c3"))}
    assert all(EDGE((x, 8), (x, 9)) in closed for x in range(4, 10))

    # Every actual B pawn move during the approach is an ordinary step.
    for stage in seam["B_projection"]:
        at = CELL(stage["A_move"][0])
        for pawn in map(CELL, stage["B_before"]):
            assert at != pawn
            assert at not in NEIGHBORS[pawn] or EDGE(at, pawn) in closed

    exit_cells = set(map(CELL, seam["final_B_squares"]))
    assert exit_cells <= east
    assert min(reference_dist[p] for p in exit_cells) == 0
    assert all(CELL("c5") not in NEIGHBORS[p] or EDGE(CELL("c5"), p) in closed
               for p in exit_cells)

    # While A stays on b/c in rows 5–8, crossing into the western region
    # in the first two B moves is possible only via d3 to c3.
    scout = set(exit_cells)
    for i in range(2):
        forbidden_contact = {(x, y) for x in (2, 3) for y in range(5, 9)}
        for b in scout:
            assert b not in forbidden_contact
            assert all(a not in NEIGHBORS[b] or EDGE(a, b) in closed for a in forbidden_contact)
        scout |= {z for p in scout for z in NEIGHBORS[p] if EDGE(p, z) not in closed}
    assert scout - east == {CELL("c3"), CELL("b3"), CELL("c4")}
    possible_a_on_third = {(x, y) for x in (2, 3) for y in range(5, 9)} - {CELL("c5")}
    for b in scout:
        assert b not in possible_a_on_third
        assert all(a not in NEIGHBORS[b] or EDGE(a, b) in closed for a in possible_a_on_third)

    result = []
    for walls_spent in range(5):
        ordinary_in_approach = 5 - walls_spent
        remaining_to_a = 12 - ordinary_in_approach
        result.append({"B_walls_spent": walls_spent, "B_walls_remaining": 4 - walls_spent,
                       "B_ordinary_distance_at_c5_at_least": 18 - ordinary_in_approach,
                       "B_turns_to_row1_if_A_avoids_file_a_at_least": 7 + remaining_to_a // 2,
                       "B_turns_with_first_three_no_contact_at_least":
                           9 + (remaining_to_a - 2) // 2})
    assert [row["B_turns_to_row1_if_A_avoids_file_a_at_least"] for row in result] == [10, 11, 11, 12, 12]
    assert [row["B_turns_with_first_three_no_contact_at_least"] for row in result] == [11, 12, 12, 13, 13]
    # In the relaxed continuation A can supply a jump pivot anywhere
    # on the allowed strip. Both straight and diagonal jumps are
    # overestimated by arbitrary open two-edge paths via such a pivot.
    allowed_a = {(x, y) for x in (2, 3) for y in range(5, 9)}
    open_neighbors = {p: {q for q in adj if EDGE(p, q) not in closed}
                      for p, adj in NEIGHBORS.items()}
    arrival_by_moves = {repair[1]}
    arrival_layers = [arrival_by_moves]
    for _ in range(5):
        arrival_by_moves = {q for p in arrival_by_moves for q in open_neighbors[p]}
        assert arrival_by_moves <= east
        arrival_layers.append(arrival_by_moves)

    for row in result:
        moves = 5 - row["B_walls_spent"]
        frontier = arrival_layers[moves]
        for turn in range(1, 19):
            pivots = {CELL("c5")} if turn == 1 else allowed_a
            one_step = {q for p in frontier for q in open_neighbors[p]}
            two_steps = {q for p in frontier for pivot in open_neighbors[p] & pivots
                         for q in open_neighbors[pivot] if q != p}
            frontier = frontier | one_step | two_steps
            if any(p[1] == 1 for p in frontier):
                row["earliest_relaxed_B_finish_with_A_in_bc5_to_bc8"] = turn
                break
        else:
            raise AssertionError("Expected the relaxed projection to reach row 1")
    assert [row["earliest_relaxed_B_finish_with_A_in_bc5_to_bc8"]
            for row in result] == [11, 12, 13, 14, 15]
    (HERE / "101-seam-exit-clock-check.json").write_text(json.dumps(result, indent=2) + "\n",
                                                        encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
