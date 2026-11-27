"""Independently replay the prefixes and verify every decreasing-rank win."""
from collections import deque
from functools import lru_cache
import json
from pathlib import Path
import re
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
base = run_path(str(HERE / "13-verify-draw.py"))
rules = base["rules"]
parse_cell, parse_wall = rules["cell"], base["wall"]
SLOTS, NEIGHBORS = (rules[k] for k in ("SLOTS", "NEIGHBORS"))
compatible, deleted, edge, movable = (rules[k] for k in ("compatible", "deleted", "edge", "movable"))
TERMINALS = ("A-wins", "B-wins")


def wall_index(slot):
    orientation, x, y = slot
    return 16 * (y - 1) + 2 * (x - 1) + (orientation == "V")


def canonical(a, b, turn, reserves, walls):
    def board_key(pa, pb, layout):
        return (pa[1], pa[0], pb[1], pb[0], ",".join(map(str, map(wall_index, layout))))

    layout = tuple(sorted(walls, key=wall_index))
    flip_a, flip_b = (10 - a[0], a[1]), (10 - b[0], b[1])
    flip_layout = tuple(sorted(((o, 9 - x, y) for o, x, y in layout), key=wall_index))
    if board_key(flip_a, flip_b, flip_layout) < board_key(a, b, layout):
        a, b, layout = flip_a, flip_b, flip_layout
    return a, b, turn, reserves, layout


@lru_cache(maxsize=4096)
def closed(layout):
    return deleted(layout)


@lru_cache(maxsize=8192)
def wall_layouts(layout):
    return tuple((wall, tuple(sorted((*layout, wall), key=wall_index)))
                 for wall in SLOTS if compatible(wall, layout))


@lru_cache(maxsize=16384)
def goal_component(layout, goal_row):
    blocked = closed(layout)
    queue = [(col, goal_row) for col in range(1, 10)]
    visited = set(queue)
    for point in queue:
        for next_cell in NEIGHBORS[point]:
            if next_cell not in visited and edge(point, next_cell) not in blocked:
                visited.add(next_cell)
                queue.append(next_cell)
    return visited


def actions(state, to_canonical=canonical):
    a, b, turn, reserves, layout = state
    pawns = (a, b)
    for target in movable(pawns[turn], pawns[1 - turn], closed(layout)):
        if target[1] == (9, 1)[turn]:
            yield TERMINALS[turn], TERMINALS[turn]
        else:
            updated = list(pawns)
            updated[turn] = target
            label = chr(96 + target[0]) + str(target[1])
            yield label, to_canonical(*updated, 1 - turn, reserves, layout)
    if reserves[turn]:
        stock = list(reserves)
        stock[turn] -= 1
        for (o, x, y), updated in wall_layouts(layout):
            if a in goal_component(updated, 9) and b in goal_component(updated, 1):
                yield o + chr(96 + x) + str(y), to_canonical(a, b, 1 - turn, tuple(stock), updated)


def replay(result):
    reserves = tuple(result["initial"])
    assert len(reserves) == 2 and all(type(x) is int and 0 <= x <= 10 for x in reserves)
    state = (5, 1), (5, 9), 0, reserves, ()
    for label in result["history"]:
        assert isinstance(state, tuple)
        state = dict(actions(state, lambda *args: args))[label]
    a, b, turn, reserves, layout = state
    named = [chr(96 + x) + str(y) for x, y in (a, b)] + ["AB"[turn]]
    assert result["position"] == named and result["reserves"] == list(reserves)
    return canonical(a, b, turn, reserves, layout)


def verified_key(raw, stock, labels):
    assert len(raw) == 3 and raw[2] in ("A", "B")
    assert all(re.fullmatch(r"[a-i][1-9]", square) for square in raw[:2])
    a, b = map(parse_cell, raw[:2])
    turn = "AB".index(raw[2])
    reserves = tuple(stock)
    assert len(reserves) == 2 and all(type(x) is int and 0 <= x <= 10 for x in reserves)
    assert all(re.fullmatch(r"[HV][a-h][1-8]", label) for label in labels)
    layout = tuple(map(parse_wall, labels))
    assert len(set(layout)) == len(layout)
    state = a, b, turn, reserves, layout
    assert canonical(*state) == state
    return state


def verify_safety(root, strategy, defender):
    assert strategy["defender"] == "AB"[defender]
    rows = {}
    for raw, stock, labels, action in strategy["rows"]:
        state = verified_key(raw, stock, labels)
        assert state not in rows and state[3] == (0, 0)
        rows[state] = action
    queue, seen = deque([root]), {root}
    checked = 0
    while queue:
        state = queue.popleft()
        assert state in rows, "Missing safety reply"
        choice = rows[state]
        legal = dict(actions(state))
        assert legal
        if state[2] == defender:
            assert choice in legal, "Illegal safety reply"
            legal = {choice: legal[choice]}
        else:
            assert choice is None, "Every threat action must be covered"
        checked += len(legal)
        for child in legal.values():
            if isinstance(child, str):
                assert child == TERMINALS[defender], "A safety policy concedes a win"
            elif child not in seen:
                seen.add(child)
                queue.append(child)
    assert seen == rows.keys()
    return {"defender": "AB"[defender], "positions": len(rows), "checked_edges": checked}


def verify(result):
    root = replay(result)
    proof = result["answer"]
    if proof is None:
        return {"name": result["name"], "verified_prefix": True, "outcome": "unknown"}
    if "route" in proof:
        assert proof["winner"] == "A" and "rows" not in proof
        assert all(re.fullmatch(r"[a-i][1-9]", square) for square in proof["route"])
        route = list(map(parse_cell, proof["route"]))
        a, b, turn, reserves, layout = root
        # Route coordinates use the same canonical root as explicit win rows.
        assert route and route[0] == a
        route_check = run_path(str(HERE / "frontier-route-check.py"))["check"]
        report = route_check(layout, route, b, reserves[1], bool(turn))
        assert report["status"] == "A wins", "Uncovered fixed-route reply"
        return {"name": result["name"], "verified_prefix": True, "outcome": "A",
                "half_turn_bound": report["half_turn_bound"],
                "projected_positions": report["projected_positions"],
                "grouped_entry_walls": report["entry_route_preserving_walls"]}
    if proof.get("draw") is True:
        assert len(proof["safety"]) == 2 and root[3] == (0, 0)
        return {"name": result["name"], "verified_prefix": True, "outcome": "draw",
                "safety": [verify_safety(root, policy, side) for side, policy in enumerate(proof["safety"])]}
    assert proof["winner"] in ("A", "B")
    winner = "AB".index(proof["winner"])
    rows = {}
    for raw, stock, labels, rank, action in proof["rows"]:
        state = verified_key(raw, stock, labels)
        assert state not in rows and type(rank) is int and rank > 0
        rows[state] = rank, action

    queue, seen = deque([root]), {root}
    checked, wall_edges = 0, 0
    while queue:
        state = queue.popleft()
        assert state in rows, "Missing proof position"
        rank, choice = rows[state]
        legal = dict(actions(state))
        assert legal
        if state[2] == winner:
            assert choice in legal, "Illegal choice"
            legal = {choice: legal[choice]}
        else:
            assert choice is None, "Every opponent action must be covered"
        checked += len(legal)
        wall_edges += sum(action[0] in "HV" for action in legal)
        for child in legal.values():
            if isinstance(child, str):
                assert child == TERMINALS[winner], "Opponent wins"
            else:
                assert child in rows and rows[child][0] < rank, "Missing reply or nondecreasing rank"
                if child not in seen:
                    seen.add(child)
                    queue.append(child)
    assert seen == rows.keys()
    return {"name": result["name"], "verified_prefix": True, "outcome": proof["winner"],
            "half_turn_bound": rows[root][0], "rows": len(rows), "checked_edges": checked,
            "checked_wall_edges": wall_edges}


if __name__ == "__main__":
    if sys.flags.optimize:
        raise RuntimeError("Run this verifier without Python optimization.")
    source = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8-sig"))
    print(json.dumps([verify(result) for result in source["results"]], indent=2))
