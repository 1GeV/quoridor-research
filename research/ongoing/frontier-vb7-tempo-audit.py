"""Find concrete defender replies that exclude short wins after each A start."""
from collections import deque
from functools import lru_cache
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
F = run_path(str(HERE / "frontier-verify.py"))
RULES = F["rules"]
actions, closed, cell = F["actions"], F["closed"], F["parse_cell"]
NEIGHBORS, edge = RULES["NEIGHBORS"], RULES["edge"]
LIMITS = (3, 5, 7, 9, 11, 13, 15)


def unchanged(*state):
    return state


@lru_cache(maxsize=4096)
def north_distances(layout):
    blocked = closed(layout)
    distances = {(column, 9): 0 for column in range(1, 10)}
    to_visit = deque(distances)
    while to_visit:
        source = to_visit.popleft()
        for dest in NEIGHBORS[source]:
            if dest not in distances and edge(source, dest) not in blocked:
                distances[dest] = distances[source] + 1
                to_visit.append(dest)
    return distances


def displacement(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def deny_horizon(state, horizon):
    """At the A turn, give each side cooperative stays and the possibility of a jump."""
    a, b, turn, _, layout = state
    assert turn == 0 and a != b
    turns = (horizon + 1) // 2
    non_jumps = (min(horizon, displacement(a, b) - 1) + 1) // 2
    capacity = 2 * turns - non_jumps
    distance = north_distances(layout)[a]
    return distance > capacity, distance, capacity


def cooperative_reach(state, horizon):
    """Allow any open jump and a stay, while keeping the current edge mask."""
    start_a, start_b, start_turn, _, layout = state
    blocked = closed(layout)
    grid = {point: tuple(dest for dest in next_cells if edge(point, dest) not in blocked)
            for point, next_cells in NEIGHBORS.items()}
    distances = north_distances(layout)
    pairs = {(start_a, start_b)}
    for ply in range(horizon):
        turn = start_turn ^ (ply % 2)
        following = set()
        turns_left = (horizon - ply + int(turn == 0)) // 2
        for a, b in pairs:
            if distances[a] > 2 * turns_left:
                continue
            own, other = (a, b) if turn == 0 else (b, a)
            destinations = {own}
            destinations.update(p for p in grid[own] if p != other)
            if other in grid[own]:
                destinations.update(p for p in grid[other] if p != own)
            for dest in destinations:
                if turn == 0 and dest[1] == 9:
                    return True
                if turn == 1 and dest[1] == 1:
                    continue
                following.add((dest, b) if turn == 0 else (a, dest))
        pairs = following
        if not pairs:
            break
    return False


def obstruct(state, horizon):
    """Pick one legal B move that prevents even a relaxed A goal arrival."""
    ranked = []
    for reply, child in actions(state, unchanged):
        if child == "B-wins":
            return {"reply": reply}, 0
        denies, distance, capacity = deny_horizon(child, horizon - 1)
        if denies:
            return {"reply": reply, "distance": distance, "maxEdges": capacity}, 0
        ranked.append((distance, reply, child))
    checks = 0
    for _, reply, child in sorted(ranked, reverse=True):
        checks += 1
        if not cooperative_reach(child, horizon - 1):
            return {"reply": reply, "relaxedTraceExhausted": True}, checks
    return None, checks


def second_defense(case, starts, horizon):
    root = (cell("e1"), cell("e9"), 0, tuple(case["initial"]), ())
    for move in case["history"]:
        root = dict(actions(root, unchanged))[move]
    roots = dict(actions(root, unchanged))
    records = []
    # Vc7 cuts the direct access from d8 to c8. Examine both continuations
    # producing that cut, then other moves only if needed.
    for first in starts:
        replies = dict(actions(roots[first], unchanged))
        first_replies = [w for w in ("Vc7", "Vc8", "Hb8") if w in replies]
        best = None
        for reply in first_replies:
            position = replies[reply]
            responses, uncovered, relaxation_checks = {}, [], 0
            for move, child in actions(position, unchanged):
                if isinstance(child, str):
                    uncovered.append(move)
                    continue
                defense, checked = obstruct(child, horizon - 3)
                relaxation_checks += checked
                if defense:
                    responses[move] = defense
                else:
                    uncovered.append(move)
            row = {"start": first, "defenderFirst": reply, "defenderPolicy": responses,
                   "uncoveredAttackerContinuations": uncovered,
                   "relaxedReachabilityCalls": relaxation_checks}
            if best is None or len(uncovered) < len(best["uncoveredAttackerContinuations"]):
                best = row
            if not uncovered:
                break
        records.append(best)
    return records


def audit(case, horizons):
    root = (cell("e1"), cell("e9"), 0, tuple(case["initial"]), ())
    for move in case["history"]:
        root = dict(actions(root, unchanged))[move]
    assert root[:3] == (cell("d8"), cell("h4"), 0)
    assert root[3] == tuple(case["reserves"])
    results = []
    for first, after_first in actions(root, unchanged):
        assert isinstance(after_first, tuple), "A can win immediately"
        replies = list(actions(after_first, unchanged))
        table = {}
        for limit in horizons:
            ranked_replies = []
            for reply, after_reply in replies:
                if isinstance(after_reply, str):
                    assert after_reply == "B-wins"
                    table[str(limit)] = {"reply": reply}
                    break
                denies, distance, capacity = deny_horizon(after_reply, limit - 2)
                if denies:
                    table[str(limit)] = {"reply": reply, "distance": distance,
                                         "maxEdges": capacity}
                    break
                ranked_replies.append((distance, reply, after_reply))
            if limit <= 9 or str(limit) in table:
                continue
            # Try the most obstructed exact reply first.
            for _, reply, after_reply in sorted(ranked_replies, reverse=True):
                if not cooperative_reach(after_reply, limit - 2):
                    table[str(limit)] = {"reply": reply, "relaxedTraceExhausted": True}
                    break
        results.append({"start": first, "deniedThrough": max(map(int, table), default=1),
                        "witnesses": table, "defenderRepliesExamined": len(replies)})
    return results


if __name__ == "__main__":
    if sys.flags.optimize:
        raise RuntimeError("Run without Python optimization")
    cases = json.loads((HERE / "frontier-roof-six-cases.json").read_text("utf-8-sig"))
    case = next(case for case in cases if case["name"] == "Vb7")
    if "--bitset" in sys.argv:
        cooperative_reach = run_path(str(HERE / "frontier-relaxed-pawn-bitset.py"))["reachable"]
    horizons = (*LIMITS, 17) if "--extended" in sys.argv else LIMITS
    results = audit(case, horizons)
    surviving = {bound: [r["start"] for r in results if str(bound) not in r["witnesses"]]
                 for bound in horizons}
    expanded = ({str(h): second_defense(case, surviving[h], h) for h in horizons if h >= 13}
                if "--second-defense" in sys.argv else None)
    print(json.dumps({"case": case, "startCount": len(results),
                      "survivingStarts": surviving, "results": results,
                      "expandedHorizons": expanded}, indent=2))
