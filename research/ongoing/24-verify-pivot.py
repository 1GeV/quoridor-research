"""Regenerate all legal successors and validate the Stage 24 rank certificates."""
from collections import deque
from functools import lru_cache
import hashlib
import json
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
rules = run_path(str(HERE / "13-verify-draw.py"))
board = rules["rules"]
wall, state = (rules[name] for name in ("wall", "state"))
SLOTS, NEIGHBORS, edge, compatible, deleted, movable, move_prefix = (
    board[name] for name in
    ("SLOTS", "NEIGHBORS", "edge", "compatible", "deleted", "movable", "move_prefix")
)
TERMINALS = ("A-wins", "B-wins")


def policy_key(raw, labels, reserve):
    pos = state(raw)
    slots = tuple(sorted(map(wall, labels)))
    assert len(set(slots)) == len(slots) and all(w in SLOTS for w in slots)
    assert type(reserve) is int and 0 <= reserve <= 3
    assert len(slots) + reserve.bit_count() == 2
    if isinstance(pos, str):
        return pos
    a, b, _ = pos
    assert a in NEIGHBORS and b in NEIGHBORS and a != b and a[1] != 9 and b[1] != 1
    return pos, slots, reserve


def build_rules(base):
    @lru_cache(maxsize=None)
    def graph(added):
        return deleted((*base, *added))

    @lru_cache(maxsize=None)
    def goal_cells(added, row):
        closed = graph(added)
        queue = [(x, row) for x in range(1, 10)]
        seen = set(queue)
        for p in queue:
            for q in NEIGHBORS[p]:
                if q not in seen and edge(p, q) not in closed:
                    queue.append(q)
                    seen.add(q)
        return seen

    @lru_cache(maxsize=None)
    def wall_candidates(added):
        return tuple((w, tuple(sorted((*added, w)))) for w in SLOTS
                     if compatible(w, (*base, *added)))

    def moves(key):
        pos, added, reserve = key
        a, b, turn = pos
        assert a in goal_cells(added, 9) and b in goal_cells(added, 1)
        pawns = (a, b)
        out = {}
        for d in movable(pawns[turn], pawns[not turn], graph(added)):
            child_pos = (a, d, False) if turn else (d, b, True)
            if d[1] == (1 if turn else 9):
                out[TERMINALS[turn], None] = TERMINALS[turn]
            else:
                out[child_pos, None] = (child_pos, added, reserve)
        assert out
        if reserve & (1 << turn):
            other_turn = (a, b, not turn)
            for w, next_added in wall_candidates(added):
                if a in goal_cells(next_added, 9) and b in goal_cells(next_added, 1):
                    out[other_turn, w] = (other_turn, next_added, reserve ^ (1 << turn))
        return out

    return moves


def verify(p, moves, expected_roots, winner):
    assert p["win"] is True and p["player"] == "AB"[winner]
    roots = set(policy_key(*r) for r in p["roots"])
    assert roots == expected_roots and len(roots) == len(p["roots"])
    rows = {}
    for raw, labels, reserve, action, rank in p["rows"]:
        key = policy_key(raw, labels, reserve)
        assert not isinstance(key, str) and key not in rows
        assert len(rank) == 2 and rank[0] == reserve.bit_count() and type(rank[1]) is int and rank[1] > 0
        rows[key] = action, tuple(rank)
    work, seen = deque(roots), set(roots)
    counter = walls_checked = 0
    successors = {}
    while work:
        key = work.popleft()
        action, rank = rows[key]
        legal = moves(key)
        if key[0][2] == winner:
            assert action is not None
            choice = state(action[0]), None if action[1] is None else wall(action[1])
            assert choice in legal
            checked = {choice: legal[choice]}
        else:
            assert action is None
            checked = legal
        successors[key] = tuple(checked.values())
        counter += len(checked)
        walls_checked += sum(w is not None for _, w in checked)
        for next_key in checked.values():
            if isinstance(next_key, str):
                assert next_key == TERMINALS[winner]
            else:
                assert rows[next_key][1] < rank
                if next_key not in seen:
                    seen.add(next_key)
                    work.append(next_key)
    assert seen == rows.keys()
    heights = {TERMINALS[winner]: 0}
    for key in sorted(rows, key=lambda k: rows[k][1]):
        heights[key] = 1 + max(heights[child] for child in successors[key])
    return {"rows": len(rows), "root_count": len(roots), "checked_edges": counter,
            "wall_edges_checked": walls_checked,
            "max_half_turns_under_policy": max(heights[r] for r in roots)}


def main():
    source = (HERE / "24-pivot-certificate.json").read_bytes()
    cert = json.loads(source)
    base = tuple(map(wall, cert["base"]))
    assert len(base) == 18 and all(w in SLOTS for w in base)
    prefix = list(zip(base[::2], base[1::2]))
    assert all(v == (w[0], w[1], 9 - w[2]) and w[0] == "H" for w, v in prefix)
    pawns, _, reserves = move_prefix(prefix + cert["pawnRounds"])
    pivot = state(["e5", "e4", "A"]), (), 3
    after_e6 = state(["e6", "e4", "B"]), (), 3
    assert tuple(pawns) == pivot[0][:2] and reserves == [1, 1]
    moves = build_rules(base)
    assert moves(pivot)[after_e6[0], None] == after_e6
    e6_responses = moves(after_e6)
    d4 = state(["e6", "d4", "A"]), None
    assert d4 in e6_responses
    other = {k for name, k in e6_responses.items() if name != d4}
    assert not any(isinstance(k, str) for k in other)
    p0, p1, p2 = cert["policies"]
    assert (state(p1["rows"][0][3][0]), p1["rows"][0][3][1]) == d4
    out = {
        "pivot": ["e5", "e4", "A"], "reserves": reserves, "old_walls": len(base),
        "prefix_half_turns": 2 * (len(prefix) + len(cert["pawnRounds"])),
        "B_win_from_pivot": verify(p0, moves, {pivot}, 1),
        "B_win_after_e6_via_d4": verify(p1, moves, {after_e6}, 1),
        "A_win_after_each_other_reply_to_e6": verify(p2, moves, other, 0),
        "legal_pawn_replies_to_e6": sum(w is None for _, w in e6_responses),
        "legal_wall_replies_to_e6": sum(w is not None for _, w in e6_responses),
        "certificate_sha256": hashlib.sha256(source).hexdigest(),
    }
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
