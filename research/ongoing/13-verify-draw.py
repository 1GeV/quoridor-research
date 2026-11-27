"""Independently verify a standard opening prefix and two safety policies."""
from collections import deque
from pathlib import Path
from runpy import run_path
import hashlib
import json

here = Path(__file__).resolve().parent
rules = run_path(str(here / "12-verify-protected-path.py"))
can_place, cell, deleted, movable, goal_distance = (
    rules[name] for name in ("can_place", "cell", "deleted", "movable", "goal_distance")
)


def wall(label):
    return label[0], ord(label[1]) - ord("a") + 1, int(label[2])


def state(raw):
    if isinstance(raw, str):
        assert raw in ("A-wins", "B-wins")
        return raw
    assert len(raw) == 3 and raw[2] in ("A", "B")
    return cell(raw[0]), cell(raw[1]), raw[2] == "B"


def check(safety, protected, start, closed):
    rows = {}
    for source, choice in safety:
        entry = state(source)
        assert not isinstance(entry, str) and entry not in rows
        rows[entry] = None if choice is None else state(choice)
    queue, seen = deque([start]), {start}
    checked, guarded = 0, 0
    while queue:
        pos = queue.popleft()
        if isinstance(pos, str):
            assert pos == ("B-wins" if protected else "A-wins")
            continue
        a, b, turn = pos
        assert a != b and a[1] != 9 and b[1] != 1 and pos in rows
        pawns = (a, b)
        moves = set()
        for target in movable(pawns[turn], pawns[not turn], closed):
            if target[1] == (1 if turn else 9):
                moves.add("B-wins" if turn else "A-wins")
            else:
                moves.add((a, target, False) if turn else (target, b, True))
        assert moves
        if turn == protected:
            assert rows[pos] in moves
            moves = {rows[pos]}
            guarded += 1
        else:
            assert rows[pos] is None
        checked += len(moves)
        for child in moves - seen:
            seen.add(child)
            queue.append(child)
    assert len(rows) == sum(not isinstance(s, str) for s in seen)
    return {"rows": len(rows), "checked_transitions": checked, "chosen_moves": guarded}


def main():
    raw = (here / "13-draw-certificate.json").read_bytes()
    cert = json.loads(raw)
    positions = [(5, 1), (5, 9)]
    board, reserves = [], [10, 10]
    for i, label in enumerate(cert["walls"]):
        player = i % 2
        w = wall(label)
        assert reserves[player] and can_place(w, board, positions)
        board.append(w)
        reserves[player] -= 1
    assert reserves == [0, 0]
    closed = deleted(board)
    trace = list(map(state, cert["trace"]))
    assert trace[0] == (positions[0], positions[1], False)
    for (a, b, turn), (ax, bx, tx) in zip(trace, trace[1:]):
        before, after = (a, b), (ax, bx)
        assert a != b and ax != bx and ax[1] != 9 and bx[1] != 1
        assert turn != tx and before[not turn] == after[not turn]
        assert after[turn] in set(movable(before[turn], before[not turn], closed))
    assert trace[-1] == state(cert["start"])
    a, b, _ = trace[-1]
    assert goal_distance(a, 9, closed) is not None and goal_distance(b, 1, closed) is not None
    print(json.dumps({
        "walls_placed": len(board),
        "pawn_moves_after_walls": len(trace) - 1,
        "position": cert["start"],
        "verified_A_safety": check(cert["safeA"], False, trace[-1], closed),
        "verified_B_safety": check(cert["safeB"], True, trace[-1], closed),
        "certificate_sha256": hashlib.sha256(raw).hexdigest(),
    }, indent=2))


if __name__ == "__main__":
    main()
