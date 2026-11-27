"""Extend the contact corridor to both adjacent east-side B starts at stock zero."""
from collections import defaultdict
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
FIXTURES = run_path(str(HERE / "187-verify-d6-two-wall-entrance-repairs.py"))
REGION = FIXTURES["DIRECT"]["REGION"]
CORRIDOR = REGION["CORRIDOR"]
RANK = CORRIDOR["TOOLS"]["RANK"]
GRAPH, RULES, REPLAY, CELL, NAME, load = (
    CORRIDOR[key] for key in ("GRAPH", "RULES", "REPLAY", "CELL", "NAME", "load")
)
OUT = HERE / "188-d6-adjacent-spent-entry-check.json"
B5, B6 = map(CELL, ("b5", "b6"))
PAWN_LIMIT = 21


def envelope(reference, start):
    path = GRAPH["path_cells"]("e5 e4 e3 d3 c3 b3 b4")
    closed = RULES["closed"](reference)
    neighbors = {square: GRAPH["neighbors"](square, closed) for square in RULES["NEIGHBORS"]}

    def defender(a, b):
        ordinary = neighbors[b] - {a}
        return ordinary | (neighbors[a] - {b} if b in neighbors[a] else set())

    frontier = {(0, start)}
    b4_arrivals = defaultdict(set)
    for count in range(1, len(path)):
        following = set()
        for index, b in frontier:
            for result in defender(path[index], b):
                n = index + (2 if result == path[index + 1] else 1)
                assert n < len(path)
                if n == len(path) - 1:
                    b4_arrivals[count].add(result)
                else:
                    following.add((n, result))
        assert all(b[1] > 1 for _, b in following)
        frontier = following
    assert not frontier

    b4 = path[-1]
    b3 = path[-2]
    all_defenders = set().union(*b4_arrivals.values())
    assert all_defenders & ({b4} | neighbors[b4]) <= {b3}
    GRAPH["check_cuts"](reference, GRAPH["path_edges"]((b4, B5)), b4, all_defenders)
    GRAPH["check_cuts"](reference, GRAPH["path_edges"]((B5, B6)), b4, all_defenders)
    at_b5, b6_turns = set(), set()
    for count, squares in b4_arrivals.items():
        for b in squares:
            if b == b3:
                possible = (neighbors[b3] - {b4}) | {B5}
            else:
                possible = defender(b4, b)
            for q in possible:
                if q == B5:
                    b6_turns.add(count + 1)
                else:
                    at_b5.update(defender(B5, q))
    assert B5 not in at_b5 and all(b[1] > 1 for b in at_b5)
    return at_b5, b6_turns


def verify():
    region = load(REGION["OUT"].name)
    reference = REPLAY(region["reference_history"])[4]
    b5_layer = set(map(CELL, region["b5_A_turn_superset"]))
    at_e5 = tuple(map(CELL, ("f5", "e6")))
    projected = {}
    for b in at_e5:
        b5_arrivals, b6_turns = envelope(reference, b)
        assert b5_arrivals <= b5_layer
        assert b6_turns and all(t <= 7 for t in b6_turns)
        projected[NAME(b)] = {"b5_A_turn": sorted(map(NAME, b5_arrivals)),
                              "b6_B_turn_after_A_actions": sorted(b6_turns)}
    stage, states = FIXTURES["fixture_data"]()
    successes = []
    for key, state in sorted(states.items()):
        board = state[4]
        assert state[3] == (3, 0)
        assert B6 in RULES["goal_component"](board, 9)
        assert B5 in RULES["goal_component"](board, 1)
        if RANK(B6, B5, 1, board, PAWN_LIMIT):
            successes.append(key)
    longest = max(t for row in projected.values() for t in row["b6_B_turn_after_A_actions"])
    return {"history": stage["history"], "projection": projected,
            "covered_layouts": successes, "uncovered_layouts": sorted(states.keys() - set(successes)),
            "b6_pawn_rank_limit": PAWN_LIMIT,
            "deadline_relative_to_e5": max(28, 2 * longest + PAWN_LIMIT)}


def main():
    assert sys.flags.optimize == 0
    result = verify()
    if sys.argv[1:] == ["--record"]:
        OUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert not sys.argv[1:] and load(OUT.name) == result
    print("Adjacent spent entries covered on", len(result["covered_layouts"]),
          "layouts. Open", len(result["uncovered_layouts"]))
    print("Deadline after e5", result["deadline_relative_to_e5"])


if __name__ == "__main__":
    main()
