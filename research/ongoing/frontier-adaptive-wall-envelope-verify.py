"""Independently verify finite pawn-only wins with a projected defender wall."""
from collections import deque
from copy import deepcopy
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
F = run_path(str(HERE / "frontier-verify.py"))
R = F["rules"]
actions, cell, wall = F["actions"], F["parse_cell"], F["parse_wall"]
closed, reachable, movable = F["closed"], F["goal_component"], F["movable"]
SLOTS, ADJ, EDGES, edge = (R[x] for x in ("SLOTS", "NEIGHBORS", "EDGES", "edge"))
identity = lambda *args: args
square = lambda p: chr(p[0] + 96) + str(p[1])
name = lambda w: w[0] + square(w[1:])
target_row = (9, 1)


def envelope(layout, a, b, turn, horizon):
    # Compute with coordinate sets instead of the generator's encoded grid.
    blocked = closed(layout)
    open_edges = {p: set(q for q in ADJ[p] if edge(p, q) not in blocked) for p in ADJ}
    pairs = {(a, b)}
    observed = set()
    for _ in range(horizon):
        next_pairs = set(pairs)  # A stay, including a wall turn, always fits the envelope.
        for pair in pairs:
            own, other = pair[turn], pair[1 - turn]
            neighbours = open_edges[own]
            observed.update(edge(own, q) for q in neighbours)
            dest = neighbours - {other}
            if other in neighbours:
                # Count the second edges even if not actually taken. In
                # particular, straight availability controls diagonal legality.
                observed.update(edge(other, q) for q in open_edges[other])
                dest |= open_edges[other] - {own}
            for p in dest:
                if p[1] != target_row[turn]:
                    next_pairs.add((pair[0], p) if turn else (p, pair[1]))
        pairs = next_pairs
        turn ^= 1
    return observed


def verify(result):
    assert result["win"] is True
    a, b, turn, stocks, layout = (5, 1), (5, 9), 0, tuple(result["initial"]), ()
    assert len(stocks) == 2 and all(type(n) is int and 0 <= n <= 10 for n in stocks)
    for label in result["history"]:
        a, b, turn, stocks, layout = dict(actions((a, b, turn, stocks, layout), identity))[label]
    assert [square(a), square(b), "AB"[turn]] == result["position"]
    assert list(stocks) == result["reserves"]
    attacker, bound = result["attacker"], result["horizon"]
    assert type(attacker) is int and attacker in (0, 1)
    assert type(bound) is int and 0 < bound <= 40
    footprint = envelope(layout, a, b, turn, bound)
    assert len(footprint) == result["edges"]
    available = {w for w in SLOTS if R["compatible"](w, layout)}
    visible = {w for w in available if footprint.intersection(EDGES[w])}
    assert set(map(name, visible)) == set(result["visibleWalls"])
    assert len(visible) == len(result["visibleWalls"]) == result["visible"]
    assert len(available - visible) == result["hidden"]

    def sort(ws):
        return tuple(sorted(ws, key=F["wall_index"]))

    rows = {}
    for pa, pb, side, reserve, time, extra, action in result["proof"]:
        parsed = tuple(map(wall, extra))
        assert parsed == sort(set(parsed)) and set(parsed) <= visible
        assert type(reserve) is int and 0 <= reserve <= stocks[1 - attacker]
        assert type(time) is int and 0 < time <= bound
        assert type(side) is int and side in (0, 1)
        assert action is None or type(action) is str
        key = (cell(pa), cell(pb), side, reserve, time, parsed)
        assert key not in rows
        rows[key] = action

    root = a, b, turn, stocks[1 - attacker], bound, ()
    todo, seen = deque([root]), {root}
    wall_replies = passes = pawn_replies = 0

    def push(state):
        if state not in seen:
            seen.add(state)
            todo.append(state)

    while todo:
        state = todo.popleft()
        assert state in rows, "Missing projected reply"
        a, b, turn, stock, time, extra = state
        occupied = a, b
        board = sort((*layout, *extra))
        raw = list(movable(occupied[turn], occupied[1 - turn], closed(board)))
        possible = [("goal" if p[1] == target_row[turn] else square(p), p) for p in raw]
        if turn == attacker:
            action = rows[state]
            assert action is not None
            possible = [(label, p) for label, p in possible if label == action]
            assert possible, "Illegal attacker move"
        else:
            assert rows[state] is None, "Missing universal branch"

        has_reply = bool(possible)
        for label, p in possible:
            pawn_replies += 1
            if label == "goal":
                assert turn == attacker, "Defender reaches goal"
                continue
            assert time > 1, "Horizon reached without winning"
            na, nb = (a, p) if turn else (p, b)
            push((na, nb, turn ^ 1, stock, time - 1, extra))

        if turn != attacker and stock:
            if available - visible:
                passes += 1
                has_reply = True
                assert time > 1
                push((a, b, turn ^ 1, stock - 1, time - 1, extra))
            for w in visible:
                if not R["compatible"](w, board):
                    continue
                child = sort((*board, w))
                if a not in reachable(child, 9) or b not in reachable(child, 1):
                    continue
                assert time > 1
                wall_replies += 1
                has_reply = True
                push((a, b, turn ^ 1, stock - 1, time - 1, sort((*extra, w))))
        assert has_reply
    assert seen == rows.keys(), "Unreachable proof row"
    return {"name": result["name"], "winner": "AB"[attacker], "bound": bound,
            "rows": len(seen), "visibleWallReplies": wall_replies, "hiddenTurns": passes,
            "pawnReplies": pawn_replies, "verifiedPrefix": True}


def rejection_test(example):
    def rejected(changed):
        try:
            verify(changed)
        except AssertionError:
            return
        raise AssertionError("Tampered proof was accepted")

    removed_row = deepcopy(example)
    removed_row["proof"].pop()
    rejected(removed_row)
    misclassified = deepcopy(example)
    misclassified["visibleWalls"].pop()
    misclassified["visible"] -= 1
    misclassified["hidden"] += 1
    rejected(misclassified)
    # In this local fixture Ve7 can close the edge e8-f8 and enable
    # the diagonal d8-e9. The edge must be in the footprint.
    p, q = cell("e8"), cell("f8")
    edges = envelope((wall("Hc8"),), cell("d8"), p, 0, 1)
    assert edge(p, q) in edges and EDGES[wall("Ve7")] & edges


if __name__ == "__main__":
    if sys.flags.optimize:
        raise RuntimeError("Run the checker without Python optimization")
    data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8-sig"))
    checked = [verify(row) for row in data if row["win"] is True]
    assert checked
    rejection_test(next(row for row in data if row["win"] is True))
    print(json.dumps({"verified": checked, "negativeChecks": 2, "straightTestInFootprint": True}, indent=2))
