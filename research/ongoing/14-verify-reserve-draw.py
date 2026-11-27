"""Check both one-reserve safety policies independently of the solver."""
from collections import deque
from functools import lru_cache
from pathlib import Path
from runpy import run_path
import hashlib
import json

HERE = Path(__file__).resolve().parent
rules = run_path(str(HERE / "13-verify-draw.py"))
wall, state, can_place, deleted, movable, goal_distance = (
    rules[name] for name in ("wall", "state", "can_place", "deleted", "movable", "goal_distance")
)
SLOTS = tuple((kind, col, row) for kind in "HV" for col in range(1, 9) for row in range(1, 9))


def verify_policy(base_walls, start, protected, records):
    rows = {}
    for raw_pos, raw_added, action in records:
        pos = state(raw_pos)
        added = None if raw_added is None else wall(raw_added)
        key = pos, added
        assert not isinstance(pos, str) and key not in rows
        if action is None:
            rows[key] = None
        else:
            rows[key] = (state(action[0]), None if action[1] is None else wall(action[1]))

    @lru_cache(maxsize=None)
    def graph(added):
        return deleted(base_walls if added is None else (*base_walls, added))

    start_key = (start, None)
    covered = {start_key}
    todo = deque([start_key])
    checked = wall_checks = chosen = 0
    unique_wall_exits = set()
    while todo:
        key = pos, added = todo.popleft()
        if isinstance(pos, str):
            assert pos == ("B-wins" if protected else "A-wins")
            continue
        assert key in rows
        a, b, turn = pos
        assert a != b and a[1] != 9 and b[1] != 1
        pawns = (a, b)
        pawn_edges = set()
        for dest in movable(pawns[turn], pawns[not turn], graph(added)):
            if dest[1] == (1 if turn else 9):
                terminal = "B-wins" if turn else "A-wins"
                pawn_edges.add((terminal, added))
            else:
                pawn_edges.add(((a, dest, False) if turn else (dest, b, True), added))
        assert pawn_edges
        wall_edges = set()
        if turn and added is None:
            for w in SLOTS:
                if can_place(w, base_walls, pawns):
                    wall_edges.add(((a, b, False), w))
        moves = pawn_edges | wall_edges
        if turn == protected:
            assert rows[key] in moves
            moves = {rows[key]}
            chosen += 1
        else:
            assert rows[key] is None
        used_walls = moves & wall_edges
        unique_wall_exits.update(w for _, w in used_walls)
        wall_checks += len(used_walls)
        checked += len(moves)
        for child in moves - covered:
            covered.add(child)
            todo.append(child)
    assert set(rows) == {(s, w) for s, w in covered if not isinstance(s, str)}
    return {"covered_rows": len(rows), "checked_edges": checked, "policy_moves": chosen,
            "checked_wall_edges": wall_checks, "distinct_wall_exits": len(unique_wall_exits)}


def main():
    source = (HERE / "14-reserve-draw-certificate.json").read_bytes()
    cert = json.loads(source)
    pawns = [(5, 1), (5, 9)]
    walls, reserves = [], [10, 10]
    for ply, label in enumerate(cert["layout"]):
        player, w = ply % 2, wall(label)
        assert reserves[player] and can_place(w, walls, pawns)
        walls.append(w)
        reserves[player] -= 1
    assert reserves == cert["reserves"] == [0, 1]
    trace = list(map(state, cert["trace"]))
    assert trace[0] == (*pawns, bool(len(walls) % 2))
    closed = deleted(walls)
    for (a, b, turn), (x, y, after_turn) in zip(trace, trace[1:]):
        before, after = (a, b), (x, y)
        assert x != y and x[1] != 9 and y[1] != 1
        assert turn != after_turn and before[not turn] == after[not turn]
        assert after[turn] in set(movable(before[turn], before[not turn], closed))
    start = state(cert["start"])
    assert trace[-1] == start
    assert all(goal_distance(pawn, row, closed) is not None for pawn, row in zip(start[:2], (9, 1)))
    print(json.dumps({
        "start": cert["start"],
        "reserves": reserves,
        "old_walls": len(walls),
        "pawn_moves_in_prefix": len(trace) - 1,
        "A_safe": verify_policy(tuple(walls), start, False, cert["safeA"]),
        "B_safe": verify_policy(tuple(walls), start, True, cert["safeB"]),
        "certificate_sha256": hashlib.sha256(source).hexdigest(),
    }, indent=2))


if __name__ == "__main__":
    main()
