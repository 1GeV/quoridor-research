"""Verify the two remaining V(c,2) crossings with stock-sensitive finite ranks."""
from collections import Counter, deque
from functools import lru_cache
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
PRIOR = run_path(str(HERE / "135-verify-vc7-vc2-reroute.py"))
ACTIONS, REPLAY, CELL, NAME, RULES, GRAPH = (
    PRIOR[key] for key in ("ACTIONS", "REPLAY", "CELL", "NAME", "RULES", "GRAPH"))
E4, D4, C4, D5, D6 = map(CELL, ("e4", "d4", "c4", "d5", "d6"))
OUT = HERE / "136-vc7-vc2-crossings-complete-check.json"
COUNTS = Counter()
HORIZON_AFTER_WALL = 14
STATE_CAP = 250000


def is_west(square):
    return square[0] <= 3


@lru_cache(maxsize=4000)
def distance_to_e4(layout):
    closed = RULES["closed"](layout)
    distance = {E4: 0}
    queue = deque([E4])
    while queue:
        point = queue.popleft()
        for dest in GRAPH["neighbors"](point, closed):
            if dest not in distance:
                distance[dest] = distance[point] + 1
                queue.append(dest)
    return distance


def verify_gate_geometry(layout):
    # A stays in the eastern component until entering files a–c.
    closed = RULES["closed"](layout)
    east = PRIOR["PREVIOUS"]["LOWER"]["EAST"]
    boundary = {GRAPH["EDGE"](p, q) for p in east
                for q in GRAPH["neighbors"](p, closed) - east}
    assert boundary == {GRAPH["EDGE"](D4, C4)}
    assert GRAPH["neighbors"](D4, closed) == {C4, D5, E4}
    assert GRAPH["neighbors"](D5, closed) == {D4, D6}
    assert GRAPH["neighbors"](D6, closed) == {D5}
    assert all(row not in (1, 9) for _, row in east)


def protected_finish(a, b):
    # In the e4 case B at d4 allows an immediate jump to c4.
    # In the other e4 cases A can reach d4, and B cannot win on its reply.
    return a == E4 and b[1] >= 3


@lru_cache(maxsize=90000)
def pawn_rank(a, b, layout, horizon):
    """Return a sufficient number of A turns and an initial pawn action."""
    if is_west(a):
        return 0, None
    if horizon == 0 or b[1] == 1:
        return None
    if horizon >= 2 and protected_finish(a, b):
        return 2, None
    closed = RULES["closed"](layout)
    distance = distance_to_e4(layout)
    candidates = sorted(RULES["movable"](a, b, closed),
                        key=lambda dest: (not is_west(dest), distance.get(dest, 81), dest))
    for dest in candidates:
        if is_west(dest):
            return 1, NAME(dest)
        if horizon == 1:
            continue
        children = []
        for reply in RULES["movable"](b, dest, closed):
            if reply[1] == 1:
                break
            proof = pawn_rank(dest, reply, layout, horizon - 1)
            if proof is None:
                break
            children.append(proof[0])
        else:
            assert children
            return 1 + max(children), NAME(dest)
    return None


@lru_cache(maxsize=12000)
def cross(state, horizon):
    a, b, turn, stocks, layout = state
    assert turn == 0 and b[1] > 1
    COUNTS[stocks[1]] += 1
    assert sum(COUNTS.values()) <= STATE_CAP
    if is_west(a):
        return 0
    if protected_finish(a, b):
        return 2
    immediate = PRIOR["direct"](state)
    if immediate is not None:
        return immediate[0]
    proof = pawn_rank(a, b, layout, horizon)
    assert proof is not None, (NAME(a), NAME(b), stocks, horizon)
    rank, action = proof
    if stocks[1] == 0:
        return rank
    assert rank > 1 and action is not None
    after = ACTIONS(state)[action]
    replies = ACTIONS(after)
    assert replies
    bound = 0
    for reply, child in replies.items():
        assert isinstance(child, tuple), (action, reply)
        if child[3][1] < stocks[1]:
            assert stocks[1] - child[3][1] == 1
            next_horizon = HORIZON_AFTER_WALL
        else:
            assert child[4] == layout
            next_horizon = rank - 1
        bound = max(bound, cross(child, next_horizon))
    return 1 + bound


def main():
    assert not sys.flags.optimize
    old = json.loads(PRIOR["OUT"].read_text(encoding="utf-8"))
    assert old["exact_positions"] == 80 and len(old["covered"]) == 78
    results = {}
    for case in old["unresolved"]:
        wall = case["extra_B_wall"]
        history = case["history"]
        state = REPLAY(history)
        assert len(history) == 54 and state[:4] == (CELL("d3"), D4, 0, (3, 2))
        verify_gate_geometry(state[4])
        before = COUNTS.copy()
        bound = cross(state, 12)
        results[wall] = {"history": history, "A_actions_to_west": bound,
                         "latest_west_arrival_half_turn": 54 + 2 * bound - 1,
                         "evaluated_states_by_B_stock": dict(COUNTS - before)}
    assert set(results) == {"Hc3", "Hd3"}
    assert [results[wall]["A_actions_to_west"] for wall in ("Hc3", "Hd3")] == [15, 19]
    output = {"cases": results, "evaluated_states": sum(COUNTS.values()),
              "all_vc2_crossings_covered": 80}
    OUT.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print("All 80 V(c,2) crossings. H(c,3) needs at most 15 A actions and H(d,3) at most 19.")
    print("Evaluated states by B stock:", dict(COUNTS))


if __name__ == "__main__":
    main()

