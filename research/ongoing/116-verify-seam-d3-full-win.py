"""Close the b7 endpoint frontier of the Stage 115 c4/d3 repair."""
from functools import lru_cache
from itertools import combinations
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
PREVIOUS = run_path(str(HERE / "115-verify-seam-d3-lower-crossing.py"))
GRAPH, RULES, CELL, NAME, ACTIONS, PROBE = (PREVIOUS[key] for key in
    ("GRAPH", "RULES", "CELL", "NAME", "ACTIONS", "PROBE"))
B7, B6 = map(CELL, ("b7", "b6"))
PAWN_CAP = 17
SPECIAL_MOVES = {"Ha7": "c7", "Hb7": "a7"}
FOLLOW_CONTACT = {("Ha7", "c6"): "c8", ("Hb7", "b7"): "a8"}


def reachable_layers(root):
    first = PREVIOUS["exact_exchange"](root, "c3")
    second = PREVIOUS["exact_exchange"](first["b3"], "b4")
    third = PREVIOUS["exact_exchange"](second["b5"], "b6")
    starts = (
        (first, "b3", "b3 b4 b5 b6 b7"),
        (second, "b5", "b5 b6 b7"),
        (third, "b7", "b7"),
    )
    closed = RULES["closed"](root[4])
    result = [set(), set(), set()]

    def pawn_destinations(defenders, pivot):
        adjacent = GRAPH["neighbors"](pivot, closed)
        one = {q for b in defenders for q in GRAPH["neighbors"](b, closed) if q != pivot}
        two = {q for b in defenders & adjacent for q in adjacent if q != b}
        return one | two

    for replies, exclude, route in starts:
        layer = [set(), set(), set()]
        for action, child in replies.items():
            if action != exclude:
                spent = 2 - child[3][1]
                layer[spent].add(child[1])
        # Each pivot is A's square after a prescribed action. The final
        # pivot accounts for the first B turn after A has reached b7.
        for pivot in map(CELL, route.split()):
            layer = [pawn_destinations(current, pivot) | (layer[i - 1] if i else set())
                     for i, current in enumerate(layer)]
        for i, squares in enumerate(layer):
            result[i].update(squares)
    assert [len(layer) for layer in result] == [15, 12, 8]
    assert all(all(row > 1 for _, row in layer) and B7 not in layer for layer in result)
    return result


def goal_action(a, b, layout):
    return min((q for q in RULES["movable"](a, b, RULES["closed"](layout)) if q[1] == 9),
               default=None)


@lru_cache(maxsize=20000)
def bounded_pawn_win(a, b, turn, layout, depth):
    if a[1] == 9:
        return True
    if b[1] == 1 or depth == 0:
        return False
    closed = RULES["closed"](layout)
    if turn == 0:
        choices = RULES["movable"](a, b, closed)
        return any(bounded_pawn_win(q, b, 1, layout, depth - 1) for q in sorted(choices))
    choices = RULES["movable"](b, a, closed)
    assert choices
    return all(bounded_pawn_win(a, q, 0, layout, depth - 1) for q in sorted(choices))


def no_wall_finish(a, b, layout, route_cap):
    if dest := goal_action(a, b, layout):
        return 1, {"goal_move": NAME(dest)}
    for path in PROBE["candidates"](a, layout, route_cap):
        try:
            GRAPH["verify_finish"](layout, path, {b}, b_has_walls=False)
        except AssertionError:
            continue
        return 2 * len(path) - 3, {"route": " ".join(map(NAME, path))}
    if bounded_pawn_win(a, b, 0, layout, PAWN_CAP):
        return PAWN_CAP, {"bounded_pawn_rank": PAWN_CAP}
    return None


def finish_with_walls(a, b, layout):
    if dest := goal_action(a, b, layout):
        return 1, {"goal_move": NAME(dest)}
    if plan := PROBE["finish"](a, layout, frozenset({b}), 8):
        wall, route = plan
        return 2 * len(route.split()) - 3 + 2 * bool(wall), {"A_wall": wall, "route": route}
    return None


def continue_one_wall(state, move, exceptional_reply=None, extra_move=None):
    after = ACTIONS(state)[move]
    assert isinstance(after, tuple)
    observed = ACTIONS(after)
    result = {}
    bound = 0
    for label, child in observed.items():
        assert isinstance(child, tuple)
        a, b, turn, stocks, layout = child
        assert turn == 0
        if stocks[1] == 0:
            verified = no_wall_finish(a, b, layout, 7)
            assert verified is not None, (move, label, NAME(b))
            cost, plan = verified
        elif label == exceptional_reply:
            assert extra_move is not None
            cost, plan = continue_one_wall(child, extra_move)
        else:
            verified = finish_with_walls(a, b, layout)
            if verified is None:
                return None
            cost, plan = verified
        result[label] = plan
        bound = max(bound, 2 + cost)
    return bound, {"A_move": move, "replies": result}


def main():
    assert not sys.flags.optimize
    prior = json.loads(PREVIOUS["OUTPUT"].read_text(encoding="utf-8"))
    history = prior["history"]
    root = PREVIOUS["BASE"]["REPLAY"](history)
    assert root[:4] == (CELL("c4"), CELL("d3"), 0, (3, 2))
    reference = root[4]
    layers = reachable_layers(root)
    zero = PROBE["finish"](B7, reference, frozenset(layers[0]), 8)
    assert zero == ("Va7", "b7 b8 b9")

    one_wall = {}
    slots = tuple(RULES["wall_layouts"](reference))
    one_count = one_bound = 0
    for slot, layout in slots:
        label = slot[0] + NAME(slot[1:])
        if B7 not in RULES["goal_component"](layout, 9):
            continue
        for b in sorted(layers[1] & RULES["goal_component"](layout, 1)):
            one_count += 1
            solution = finish_with_walls(B7, b, layout)
            if solution is None:
                move = SPECIAL_MOVES.get(label, "b8")
                exception = "c6" if label == "Ha7" else "b7" if label == "Hb7" else None
                if label in SPECIAL_MOVES:
                    assert b == B6
                solution = continue_one_wall((B7, b, 0, (3, 1), layout), move, exception,
                                             FOLLOW_CONTACT.get((label, exception)))
            assert solution is not None, (label, NAME(b))
            bound, policy = solution
            one_bound = max(one_bound, bound)
            one_wall.setdefault(label, {})[NAME(b)] = {"bound": bound, "policy": policy}

    two_count = two_bound = 0
    rank_only = []
    for (slot, layout), (other, _) in combinations(slots, 2):
        if not RULES["compatible"](other, layout):
            continue
        a, b = slot[0] + NAME(slot[1:]), other[0] + NAME(other[1:])
        combined = GRAPH["add_wall"](layout, b)
        if B7 not in RULES["goal_component"](combined, 9):
            continue
        for defender in sorted(layers[2] & RULES["goal_component"](combined, 1)):
            two_count += 1
            solution = no_wall_finish(B7, defender, combined, 7)
            assert solution is not None, (a, b, NAME(defender))
            bound, policy = solution
            two_bound = max(two_bound, bound)
            if "bounded_pawn_rank" in policy:
                rank_only.append([a, b, NAME(defender)])
    assert two_count == 22047

    bound_at_arrival = max(5, one_bound, two_bound)
    # Eleven half-turns to b7, then one defender reply, then the finish.
    result = {"history": history, "B_squares_by_walls_spent": [sorted(map(NAME, x)) for x in layers],
              "unchanged_layout_plan": zero, "one_wall_cases": one_count, "one_wall_bound": one_bound,
              "one_wall_policies": one_wall, "two_wall_cases": two_count, "two_wall_bound": two_bound,
              "two_wall_rank_cases": rank_only, "bound_after_B_reply_to_b7": bound_at_arrival,
              "bound_from_turn_56": 12 + bound_at_arrival}
    (HERE / "116-seam-d3-full-win-check.json").write_text(json.dumps(result, separators=(",", ":")) + "\n",
                                                         encoding="utf-8")
    print("Verified b7 endpoints", [len(layer) for layer in layers], one_count, two_count,
          "bounds", one_bound, two_bound, "rank cases", rank_only, "bound from turn 56", 12 + bound_at_arrival)


if __name__ == "__main__":
    main()

