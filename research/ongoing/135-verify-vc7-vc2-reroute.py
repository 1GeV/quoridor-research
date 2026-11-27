"""Check the V(c,2) reroute after the Stage 132 jump to d3."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
PREVIOUS = run_path(str(HERE / "134-verify-vc7-crossing-obstructions.py"))
ACTIONS, REPLAY, CELL, NAME, RULES, GRAPH, PAWNS = (
    PREVIOUS[key] for key in ("ACTIONS", "REPLAY", "CELL", "NAME", "RULES", "GRAPH", "PAWNS"))
D3, D4, D5, C4 = map(CELL, ("d3", "d4", "d5", "c4"))
VC2 = GRAPH["WALL"]("Vc2")
OUT = HERE / "135-vc7-vc2-reroute-check.json"
LOCAL_WALLS = ("Vd3", "Hd4", "Hc4", "Vd4", "Hd3", "He3", "Hc3")
CAP = 26000
FALLBACK_COUNTS = Counter()


def west(square):
    return square[0] <= 3


def blocked_arrivals(prefix):
    position = REPLAY(prefix)
    arrivals = {}
    for first, first_state in ACTIONS(position).items():
        assert isinstance(first_state, tuple)
        _, defender, _, stock, layout = first_state
        for second, second_state in ACTIONS((D5, defender, 1, stock, layout)).items():
            assert isinstance(second_state, tuple)
            moves = PAWNS(second_state)
            if C4 in moves or D3 not in moves:
                continue
            _, defender, _, stock, layout = second_state
            for third, arrival in ACTIONS((D3, defender, 1, stock, layout)).items():
                assert isinstance(arrival, tuple)
                if VC2 in arrival[4] and not any(west(q) for q in PAWNS(arrival)):
                    arrivals.setdefault(arrival, prefix + [first, "d5", second, "d3", third])
    return arrivals


@lru_cache(maxsize=25000)
def direct(state):
    # On a graph with V(c,2), the eastern region has only d4–c4 as
    # an ordinary exit to either goal. The argument is in Stage 135.
    moves = sorted(PAWNS(state))
    for dest in moves:
        if west(dest):
            return 1, NAME(dest)
    if D4 in moves and state[1][1] >= 3:
        return 2, "d4"
    return None


def combine(replies, solver):
    bound = 0
    for reply in replies.values():
        if not isinstance(reply, tuple):
            return None
        proof = solver(reply)
        if proof is None:
            return None
        bound = max(bound, proof[0])
    assert bound
    return 1 + bound


@lru_cache(maxsize=12000)
def after_switch(state):
    if proof := direct(state):
        return proof
    for action in ("Hd4", "Hc4"):
        # Look up just the requested A wall. The exact B menu follows.
        a, b, _, stock, layout = state
        if not stock[0]:
            continue
        slot = GRAPH["WALL"](action)
        if not RULES["compatible"](slot, layout):
            continue
        added = GRAPH["add_wall"](layout, action)
        if a not in RULES["goal_component"](added, 9) or b not in RULES["goal_component"](added, 1):
            continue
        reply_position = (a, b, 1, (stock[0] - 1, stock[1]), added)
        bound = combine(ACTIONS(reply_position), direct)
        if bound is not None:
            return bound, action
    return None


@lru_cache(maxsize=26000)
def limited(state, depth):
    FALLBACK_COUNTS["positions"] += 1
    assert FALLBACK_COUNTS["positions"] <= CAP
    if proof := direct(state):
        if proof[0] <= depth:
            return proof
    if depth <= 1:
        return None
    listed = (*LOCAL_WALLS, *map(NAME, sorted(PAWNS(state))))
    choices = ACTIONS(state)
    for action in listed:
        child = choices.get(action)
        if not isinstance(child, tuple):
            continue
        ordered = dict(sorted(ACTIONS(child).items(),
                              key=lambda item: (item[0][0] in "HV", item[0])))
        bound = combine(ordered, lambda reply: limited(reply, depth - 1))
        if bound is not None:
            return bound, action
    return None


def main():
    assert not sys.flags.optimize
    prior = json.loads(PREVIOUS["OUT"].read_text(encoding="utf-8"))
    prefix = prior["prefix_through_Vd5"]
    start = REPLAY(prefix)
    layout = GRAPH["add_wall"](start[4], "Vc2")
    closed = RULES["closed"](layout)
    east = PREVIOUS["LOWER"]["EAST"]
    boundary = {GRAPH["EDGE"](p, q) for p in east for q in GRAPH["neighbors"](p, closed) - east}
    assert boundary == {GRAPH["EDGE"](D4, C4)}
    assert all(row not in (1, 9) for _, row in east)
    roots = blocked_arrivals(prefix)
    assert len(roots) == 80
    covered, unresolved = [], []
    counts = Counter()
    remaining_walls = set()
    for state, history in roots.items():
        assert REPLAY(history) == state and len(history) == 54
        proof = after_switch(state)
        if proof is None:
            prepared = ACTIONS(state).get("Vd3")
            if prepared is not None:
                bound = combine(ACTIONS(prepared), after_switch)
                if bound is not None:
                    proof = bound, "Vd3"
        if proof is None:
            extra = set(state[4]) - set(layout)
            assert len(extra) == 1
            wall = PREVIOUS["wall_name"](next(iter(extra)))
            if wall in ("He4", "Vb3"):
                proof = limited(state, 4)
                assert proof == (4, "d5")
            else:
                remaining_walls.add(wall)
                unresolved.append({"extra_B_wall": wall, "history": history})
                continue
        assert proof[0] <= 4
        counts[proof[1]] += 1
        covered.append({"history": history, "first_action": proof[1], "A_moves_to_west": proof[0]})
    assert remaining_walls == {"Hc3", "Hd3"}
    assert len(covered) == 78 and len(unresolved) == 2
    result = {"prefix_through_Vd5": prefix, "exact_positions": len(roots),
              "covered": covered, "unresolved": unresolved,
              "starting_action_counts": dict(counts), "budgeted_recursive_states": FALLBACK_COUNTS["positions"]}
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print("Verified 78 of 80 V(c,2) reroutes within four A turns.")
    print("First actions", dict(counts), "remaining", sorted(remaining_walls))


if __name__ == "__main__":
    main()

