"""Replay each blocked two-wall history and independently check its winning ranks."""
from collections import Counter, deque
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
FRONTIER = run_path(str(HERE / "187-verify-d6-two-wall-entrance-repairs.py"))
ACTIONS, load, RULES = (FRONTIER[key] for key in ("ACTIONS", "load", "RULES"))
OUT = HERE / "190-d6-two-wall-ranked-check.json"
POLICY = "190-d6-two-wall-ranked-policies.json"
CELL_COUNT = 81
LIVE_STATES = 2 * CELL_COUNT * CELL_COUNT


def encode(square_a, square_b, turn):
    x, y = square_a
    a_index = (y - 1) * 9 + x - 1
    x, y = square_b
    b_index = (y - 1) * 9 + x - 1
    return 2 * (a_index * CELL_COUNT + b_index) + turn


def decode(number):
    assert 0 <= number < LIVE_STATES
    combined, turn = divmod(number, 2)
    a, b = divmod(combined, CELL_COUNT)
    return (a % 9 + 1, a // 9 + 1), (b % 9 + 1, b // 9 + 1), turn


def verify_rank(state, proof, winner, counts):
    a, b, side, _, board = state
    root = encode(a, b, side)
    rows = {}
    for number, rank, choice in proof["rows"]:
        assert type(number) is int and type(rank) is int and rank > 0
        assert number not in rows
        rows[number] = (rank, choice)
    assert rows[root][0] == proof["rank"]
    goal = (9, 1)
    closed = RULES["closed"](board)
    seen = {root}
    queue = deque([root])
    while queue:
        number = queue.popleft()
        a, b, side = decode(number)
        assert a != b and a[1] != goal[0] and b[1] != goal[1]
        assert a in RULES["goal_component"](board, 9) and b in RULES["goal_component"](board, 1)
        mover, opponent = (a, b) if side == 0 else (b, a)
        moves = RULES["movable"](mover, opponent, closed)
        assert moves
        successors = set()
        for destination in moves:
            if destination[1] == goal[side]:
                successors.add(LIVE_STATES + side)
            elif side == 0:
                successors.add(encode(destination, b, 1))
            else:
                successors.add(encode(a, destination, 0))
        rank, choice = rows[number]
        if side == winner:
            assert type(choice) is int and choice in successors
            successors = {choice}
        else:
            assert choice is None
        counts["transitions"] += len(successors)
        for child in successors:
            if child >= LIVE_STATES:
                assert child == LIVE_STATES + winner
            else:
                assert rows[child][0] < rank
                if child not in seen:
                    seen.add(child)
                    queue.append(child)
    assert seen == rows.keys()
    counts["states"] += len(seen)
    return proof["rank"]


def main():
    assert sys.flags.optimize == 0
    frontier, states = FRONTIER["fixture_data"]()
    certificate = load(POLICY)
    assert certificate["history"] == frontier["history"]
    assert certificate["results"].keys() == states.keys()
    repairs, deadlines = {}, {}
    fixed = Counter()
    pruned = Counter()
    for name, state in sorted(states.items()):
        assert state[3] == (3, 0)
        proof = certificate["results"][name]
        wall = proof["wall"]
        if wall is not None:
            assert wall == "Va7"
            restricted_rank = verify_rank(state, proof["reducedBwinPolicy"], 1, pruned)
            state = ACTIONS(state)[wall]
            assert state[2:4] == (1, (2, 0))
            repairs[name] = restricted_rank
        else:
            assert "reducedBwinPolicy" not in proof
        rank = verify_rank(state, proof["winnerPolicy"], 0, fixed)
        deadlines[name] = 48 + int(bool(wall)) + rank
    assert len(repairs) == 4
    result = {"history": frontier["history"], "full_rule_A_win_layout_count": len(states),
              "restricted_B_win_deadlines_from_half_turn_48": repairs,
              "actual_A_absolute_deadlines": deadlines, "latest_finish": max(deadlines.values()),
              "A_certificate_checks": dict(fixed), "restricted_B_checks": dict(pruned)}
    if sys.argv[1:] == ["--record"]:
        OUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert not sys.argv[1:] and load(OUT.name) == result
    print("Validated", len(states), "of", len(states), "full-stock A wins by", result["latest_finish"])
    print("Pawn-only B wins repaired by Va7", repairs)
    print("Winning certificate replay sizes", dict(fixed), dict(pruned))


if __name__ == "__main__":
    main()
