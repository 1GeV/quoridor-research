"""Verify forced ordinary pawn progress through the d3–c3 crossing."""
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
AUDIT = run_path(str(HERE / "99-verify-d5-seam.py"))
PROJECTION = run_path(str(HERE / "91-b7-contact-projection.py"))
RULES = AUDIT["RULES"]
REPLAY = AUDIT["REPLAY"]
CELL = AUDIT["CELL"]
NAME = AUDIT["square"]
NEIGHBORS = AUDIT["NEIGHBORS"]
EDGE = AUDIT["EDGE"]
ACTIONS = AUDIT["ACTION"]


def main():
    assert not sys.flags.optimize
    predecessor = AUDIT["BASE"]["LOAD"]("99-d5-seam-check.json")["history"]
    block = REPLAY(predecessor + ["Vc4"])
    repair = ACTIONS(block)["Vd3"]
    assert repair[:4] == (CELL("d5"), CELL("f4"), 1, (3, 4))
    steps = ["d5", "d4", "d3", "c3", "c4", "c5"]
    positions = list(map(CELL, steps))
    route_edges = [EDGE(a, b) for a, b in zip(positions, positions[1:])]
    layout = repair[4]
    closed = RULES["closed"](layout)
    assert set(route_edges).isdisjoint(closed)
    possible_b = {repair[1]}
    results = []
    for i, (a, dest) in enumerate(zip(positions, positions[1:])):
        assert a not in possible_b
        remaining = frozenset(route_edges[i:])
        attackers = PROJECTION["WALL_CUTS"](layout, remaining)
        lost_table = {}
        for wall, child in attackers:
            a_connected = a in RULES["goal_component"](child, 9)
            b_connected = possible_b & RULES["goal_component"](child, 1)
            assert not a_connected or not b_connected, (NAME(a), wall, b_connected)
            label = wall[0] + NAME(wall[1:])
            lost_table[label] = {"A_loses_route": not a_connected,
                                 "all_B_squares_lose_route": not b_connected}
        permitted_deletions = PROJECTION["wall_footprint"](layout) - remaining if i else frozenset()
        next_b = possible_b | {q for p in possible_b
                              for q in PROJECTION["PROJECT_PAWNS"](p, a, closed, permitted_deletions)}
        assert dest not in next_b and all(p[1] > 1 for p in next_b)
        results.append({"A_move": [NAME(a), NAME(dest)],
                        "B_before": sorted(map(NAME, possible_b)),
                        "B_after": sorted(map(NAME, next_b)),
                        "incompatible_with_route_legality": lost_table})
        possible_b = next_b

    report = {"history_before_A_repair": predecessor + ["Vc4"], "repair": "Vd3",
              "A_route": steps, "B_projection": results, "bound_to_c5": 11,
              "final_B_squares": sorted(map(NAME, possible_b))}
    (HERE / "100-d5-seam-transfer-check.json").write_text(json.dumps(report, indent=2) + "\n",
                                                          encoding="utf-8")
    print("A forces arrival at c5 in eleven half-turns. B squares:", report["final_B_squares"])


if __name__ == "__main__":
    main()
