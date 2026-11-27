"""Close four western arrivals in the V(c,7) branch while B is still east."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
PREVIOUS = run_path(str(HERE / "137-verify-vc7-west-c4-d5-win.py"))
LOWER = PREVIOUS["LOWER"]
ACTIONS, REPLAY, CELL, NAME, RULES, GRAPH = (
    LOWER[key] for key in ("ACTIONS", "REPLAY", "CELL", "NAME", "RULES", "GRAPH"))
PROBE = PREVIOUS["PROBE"]
C4 = CELL("c4")
EAST = set(map(CELL, ("e3", "e4", "e5", "f4")))
INITIAL = {"Ha7": "c5", "Ha8": "c5", "Hb7": "b4", "Hb8": "c5", "Hc4": "b4", "Va8": "c5"}
CENTER = "c4 c5 c6 c7 c8 c9"
WEST = "c4 b4 b5 b6 b7 b8 b9"
DETOUR = "c4 c3 b3 b4 b5 b6 b7 b8 b9"
OUTPUT = HERE / "138-vc7-west-c4-east-family-check.json"


def two_pawn_reply_positions(prefix):
    root = REPLAY(prefix)
    route_histories = {}

    def pawn_replies(board, history):
        for target in sorted(RULES["movable"](board[1], board[0], RULES["closed"](board[4]))):
            assert target[1] > 1
            yield (board[0], target, 0, board[3], board[4]), history + [NAME(target)]

    def pawn_step(board, choices, history):
        legal = set(RULES["movable"](*board[:2], RULES["closed"](board[4])))
        dest = next(CELL(square) for square in choices if CELL(square) in legal)
        return (dest, board[1], 1, board[3], board[4]), history + [NAME(dest)]

    for before_d5, first_history in pawn_replies(root, prefix):
        after_d5, first_history = pawn_step(before_d5, ("d5",), first_history)
        for before_next, second_history in pawn_replies(after_d5, first_history):
            after_next, second_history = pawn_step(before_next, ("c4", "d3", "d4"), second_history)
            if after_next[0][0] <= 3:
                route_histories.setdefault(after_next, second_history)
                continue
            for before_exit, third_history in pawn_replies(after_next, second_history):
                west, third_history = pawn_step(before_exit, ("c5", "b4", "c4", "b3", "c3"), third_history)
                route_histories.setdefault(west, third_history)
    assert len(route_histories) == 11
    return route_histories


def routes_from_c4():
    return tuple((None, route) for route in (CENTER, WEST, DETOUR, "c4 c5 b5 b6 b7 b8 b9",
                 "c4 c5 c6 b6 b7 b8 b9", "c4 b4 b5 b6 c6 c7 c8 c9", "c4 b4 b5 c5 c6 c7 c8 c9",
                 "c4 c5 c6 c7 b7 b8 b9"))


def verify_route(pivot, layout, defenders, plan):
    own, route = plan
    path = GRAPH["path_cells"](route)
    assert path[0] == pivot and defenders
    if own:
        layout = PROBE["wall"](pivot, layout, defenders, own)
        assert layout is not None
        GRAPH["check_cuts"](layout, GRAPH["path_edges"](path), pivot, defenders)
        defenders = GRAPH["project"](defenders, pivot, RULES["closed"](layout))
    GRAPH["verify_finish"](layout, path, defenders, b_has_walls=True)
    return 2 * len(path) - 3 + 2 * bool(own)


@lru_cache(maxsize=5000)
def candidate(pivot, layout, defenders):
    if pivot == C4:
        for plan in routes_from_c4():
            try:
                verify_route(pivot, layout, defenders, plan)
            except AssertionError:
                continue
            return plan
    return PROBE["finish"](pivot, layout, defenders, 9)


def prove_leaf(pivot, layout, defenders, payload=None, *, generate):
    if generate:
        found = candidate(pivot, layout, frozenset(defenders))
        if found:
            payload = {"plan": list(found)}
        else:
            payload = {"split": {}}
            for square in sorted(defenders):
                option = candidate(pivot, layout, frozenset({square}))
                assert option, (NAME(pivot), NAME(square), layout)
                payload["split"][NAME(square)] = list(option)
    if "split" in payload:
        assert payload["split"].keys() == {NAME(b) for b in defenders}
        bound = max(verify_route(pivot, layout, {square}, payload["split"][NAME(square)])
                    for square in defenders)
    else:
        bound = verify_route(pivot, layout, defenders, payload["plan"])
    return payload, bound


def prepare(pivot, layout, defenders, move):
    if move[0] in "HV":
        repaired = PROBE["wall"](pivot, layout, defenders, move)
        assert repaired is not None
        return pivot, repaired
    destination = CELL(move)
    assert destination in GRAPH["neighbors"](pivot, RULES["closed"](layout))
    assert destination not in defenders
    return destination, layout


def check_second(pivot, layout, defenders, first, *, generate, saved=None):
    count = 0
    policies = {}
    bound = 0
    move = INITIAL.get(first, "Va7")
    if first == "Va7":
        payload, bound = prove_leaf(pivot, layout, defenders, saved, generate=generate)
        return payload, bound, count
    pivot, prepared = prepare(pivot, layout, defenders, move)
    # An actual first pawn action leaves all B walls available. The
    # overestimate here continues to allow walls regardless of stock.
    # Use exact pawn destinations at this turn to avoid fictitious diagonals.
    for reply, board, squares in PROBE["replies"](pivot, prepared, defenders):
        if reply == "pawn":
            squares = {dest for b in defenders for dest in
                       RULES["movable"](b, pivot, RULES["closed"](prepared))}
            assert all(b[1] > 1 for b in squares)
        plan, child_bound = prove_leaf(pivot, board, squares,
                                        None if generate else saved[reply], generate=generate)
        count += 1
        bound = max(bound, child_bound)
        policies[reply] = plan
    if not generate:
        assert saved.keys() == policies.keys()
    return policies, 2 + bound, count


def main():
    assert not sys.flags.optimize
    reference = json.loads(LOWER["OUT"].read_text(encoding="utf-8"))
    prefix = reference["prefix_through_cut"] + ["Vd5"]
    origin = REPLAY(prefix)
    layout = origin[4]
    histories = two_pawn_reply_positions(prefix)
    selected = {NAME(state[1]): history for state, history in histories.items()
                if state[0] == C4 and state[1] in EAST}
    assert selected.keys() == {NAME(square) for square in EAST}
    for name, history in selected.items():
        assert REPLAY(history) == (C4, CELL(name), 1, (3, 4), layout)
    generate = sys.argv[1:] == ["--generate"]
    if generate:
        saved = {}
    else:
        assert not sys.argv[1:]
        saved = json.loads(OUTPUT.read_text(encoding="utf-8"))

    first_menu = {reply: (board, squares) for reply, board, squares in PROBE["replies"](C4, layout, EAST)}
    first_menu["pawn"] = (layout, {dest for b in EAST for dest in
                                  RULES["movable"](b, C4, RULES["closed"](layout))})
    assert all(b[1] > 1 for b in first_menu["pawn"][1])
    policies, counts, bound = {}, Counter(), 0
    for first, (board, defender) in first_menu.items():
        payload, distance, observations = check_second(
            C4, board, defender, first, generate=generate,
            saved=None if generate else saved["plans"][first])
        policies[first] = payload
        counts["second_observations"] += observations
        bound = max(bound, 1 + distance)
    result = {"history_through_Vd5": prefix, "arrival_histories": selected, "plans": policies,
              "first_observations": len(first_menu), "second_observations": counts["second_observations"],
              "A_bound_from_west_arrival": bound, "latest_winning_half_turn": 55 + bound}
    if generate:
        OUTPUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert saved == result
    print("Verified", len(selected), "c4 arrivals.",
          len(first_menu), "first observations and", counts["second_observations"], "second observations.",
          "Latest finish", 55 + bound)


if __name__ == "__main__":
    main()

