"""Replay the bounded defender policy and independently check every leaf."""
from copy import deepcopy
from collections import deque
from functools import lru_cache
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
RULES = run_path(str(HERE / "frontier-verify.py"))
ADJ = RULES["NEIGHBORS"]
edge, cell = RULES["edge"], RULES["parse_cell"]
actions, closed = RULES["actions"], RULES["closed"]


def identity(*fields):
    return fields


@lru_cache(maxsize=4096)
def coordinate_grid(board):
    blocked = closed(board)
    neighbors = {p: frozenset(q for q in adjacent if edge(p, q) not in blocked)
                 for p, adjacent in ADJ.items()}
    distances = {(column, 9): 0 for column in range(1, 10)}
    queue = deque(distances)
    while queue:
        source = queue.popleft()
        for destination in neighbors[source]:
            if destination not in distances:
                distances[destination] = distances[source] + 1
                queue.append(destination)
    return neighbors, distances


def relaxed_finish(state, remaining):
    a, b, turn, _, board = state
    neighbors, distances = coordinate_grid(board)
    # Distances can reject a leaf when even giving every possible jump to
    # A cannot cover its static distance to row 9.
    gap = abs(a[0] - b[0]) + abs(a[1] - b[1])
    slow_plies = min(remaining, gap - 1)
    a_turn_first = int(turn == 0)
    max_edges = 2 * ((remaining + a_turn_first) // 2) - ((slow_plies + a_turn_first) // 2)
    if distances.get(a, 82) > max_edges:
        return False
    # Independently propagate coordinate pairs once the static bound
    # cannot settle the leaf. Every open two-edge jump is admitted.
    layers = {(a, b)}
    for _ in range(remaining):
        next_layer = set(layers)
        for pair in layers:
            own, other = pair[turn], pair[1 - turn]
            targets = neighbors[own] - {other}
            if other in neighbors[own]:
                targets |= neighbors[other] - {own}
            for target in targets:
                if turn == 0:
                    if target[1] == 9:
                        return True
                    next_layer.add((target, other))
                elif target[1] != 1:
                    next_layer.add((other, target))
        turn ^= 1
        layers = next_layer
    return False


def verify_extra(root, horizon, certificate):
    assert certificate["horizon"] == horizon and certificate["status"] == "candidate"
    proof = {}
    for (a, b, turn, stock, walls), left, decision in certificate["proof"]:
        state = (cell(a), cell(b), turn, tuple(stock),
                 tuple(map(RULES["parse_wall"], walls)))
        key = state, left
        assert key not in proof and 0 <= left <= horizon
        proof[key] = decision

    queue, seen = [(root, horizon)], set()
    grouped = replayed = 0
    for state, left in queue:
        if isinstance(state, str):
            assert state == "B-wins", "A can reach the goal"
            continue
        key = state, left
        if key in seen:
            continue
        seen.add(key)
        decision = proof[key]
        kind = decision["kind"]
        if kind == "relaxation":
            assert not relaxed_finish(state, left)
            continue
        assert left > 0
        a, b, turn, stock, layout = state
        children = dict(actions(state, identity))
        if kind == "reply":
            assert turn == 1
            children = {decision["move"]: children[decision["move"]]}
        else:
            assert turn == 0 and kind == "all"
            if decision["wallMovesGrouped"]:
                assert not relaxed_finish((a, b, 1, stock, layout), left - 1)
                grouped += sum(move[0] in "HV" for move in children)
                children = {move: child for move, child in children.items()
                            if move[0] not in "HV"}
        replayed += len(children)
        queue.extend((child, left - 1) for child in children.values())
    assert seen == proof.keys()
    return len(seen), replayed, grouped


def verify(case, certificate, horizon, *, check_relaxation=relaxed_finish, partial=False,
           continuations=None):
    assert case == certificate["case"]
    root = cell("e1"), cell("e9"), 0, (10, 10), ()
    for move in case["history"]:
        root = dict(actions(root, identity))[move]
    assert root[:3] == (cell("d8"), cell("h4"), 0) and root[3] == (5, 6)
    first_moves = dict(actions(root, identity))
    simple = {row["start"]: row["witnesses"][str(horizon)]["reply"]
              for row in certificate["results"] if str(horizon) in row["witnesses"]}
    expanded = {row["start"]: row for row in certificate["expandedHorizons"][str(horizon)]}
    assert simple.keys().isdisjoint(expanded.keys())
    assert simple.keys() | expanded.keys() == first_moves.keys()
    verified_local_leaves = verified_b_replies = 0
    unresolved = {}
    extras = set()
    extra_rows = extra_moves = grouped_attacker_walls = 0

    def verify_leaf(state, remaining):
        nonlocal verified_local_leaves
        assert state == "B-wins" or (
            isinstance(state, tuple) and not check_relaxation(state, remaining))
        verified_local_leaves += 1

    for move, child in first_moves.items():
        assert isinstance(child, tuple), "Attacker reached the goal"
        b_replies = dict(actions(child, identity))
        if move in simple:
            verify_leaf(b_replies[simple[move]], horizon - 2)
            verified_b_replies += 1
            continue
        row = expanded[move]
        uncovered = set(row["uncoveredAttackerContinuations"])
        if uncovered and continuations is None:
            assert partial, "Incomplete defender policy"
            unresolved[move] = sorted(uncovered)
        defended = b_replies[row["defenderFirst"]]
        assert isinstance(defended, tuple)
        verified_b_replies += 1
        a_responses = dict(actions(defended, identity))
        assert uncovered.isdisjoint(row["defenderPolicy"].keys())
        assert a_responses.keys() == uncovered | row["defenderPolicy"].keys()
        for response, after_a in a_responses.items():
            if response in uncovered:
                if continuations is not None:
                    suffix = (move, row["defenderFirst"], response)
                    count, moves, grouped = verify_extra(after_a, horizon - 3, continuations[suffix])
                    extras.add(suffix)
                    extra_rows += count
                    extra_moves += moves
                    grouped_attacker_walls += grouped
                continue
            assert isinstance(after_a, tuple), "Attacker reached the goal"
            decision = row["defenderPolicy"][response]["reply"]
            verify_leaf(dict(actions(after_a, identity))[decision], horizon - 4)
            verified_b_replies += 1
    if continuations is not None:
        assert extras == continuations.keys()
    return {"horizon": horizon, "attackerStarts": len(first_moves),
            "oneReplyPolicies": len(simple), "twoReplyPolicies": len(expanded),
            "concreteDefenderReplies": verified_b_replies, "relaxedLeaves": verified_local_leaves,
            "continuations": len(extras), "continuationRows": extra_rows,
            "continuationMoves": extra_moves, "groupedAttackerWalls": grouped_attacker_walls,
            "unresolved": unresolved}


if __name__ == "__main__":
    if sys.flags.optimize:
        raise RuntimeError("Run without Python optimization")
    case = next(c for c in json.loads((HERE / "frontier-roof-six-cases.json").read_text("utf-8-sig"))
                if c["name"] == "Vb7")
    if "--extended" in sys.argv:
        candidate = json.loads((HERE / "frontier-vb7-tempo-extended.json").read_text("utf-8-sig"))
        fast_relaxation = run_path(str(HERE / "frontier-relaxed-pawn-bitset.py"))["reachable"]
        continuations = None
        if "--compose" in sys.argv:
            details = json.loads((HERE / "frontier-vb7-continuation-defense.json").read_text("utf-8"))
            continuations = {tuple(row["suffix"]): row for row in details}
        print(json.dumps(verify(case, candidate, 17, check_relaxation=fast_relaxation, partial=True,
                                continuations=continuations),
                         indent=2))
        sys.exit(0)
    candidate = json.loads((HERE / "frontier-vb7-tempo-audit.json").read_text("utf-8-sig"))
    reports = [verify(case, candidate, horizon) for horizon in (13, 15)]
    broken = deepcopy(candidate)
    policy = broken["expandedHorizons"]["15"][0]["defenderPolicy"]
    policy.pop(next(iter(policy)))
    try:
        verify(case, broken, 15)
    except AssertionError:
        rejected = 1
    else:
        raise RuntimeError("Incomplete defender policy was accepted")
    print(json.dumps({"reports": reports, "tamperRejections": rejected}, indent=2))
