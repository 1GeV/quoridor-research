"""Bounded geometry and legal-prefix checks for the H(a,5) transfer."""
from collections import Counter
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
CORE = {"Vb5", "Vb7", "Va6", "Hb8"}
ROOM = {f"{x}{y}" for x in "ab" for y in (6, 7, 8)}
GOALS = {row: {f"{x}{row}" for x in "abcdefghi"} for row in (1, 9)}


def neighbor(p, dx, dy):
    x, y = ord(p[0]) + dx, int(p[1]) + dy
    if ord("a") <= x <= ord("i") and 1 <= y <= 9:
        return chr(x) + str(y)


def graph(walls):
    board = {x + str(y): set() for x in "abcdefghi" for y in range(1, 10)}
    for p in board:
        board[p] = {q for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]
                    if (q := neighbor(p, dx, dy))}
    for w in walls:
        p = w[1:]
        dx, dy = (1, 0) if w[0] == "H" else (0, 1)
        for u in (p, neighbor(p, dx, dy)):
            v = neighbor(u, dy, dx)
            board[u].remove(v)
            board[v].remove(u)
    return board


def compatible(w, old):
    for v in old:
        if v[1:] == w[1:]:
            return False
        if v[0] == w[0] == "H" and v[2] == w[2] and abs(ord(v[1])-ord(w[1])) <= 1:
            return False
        if v[0] == w[0] == "V" and v[1] == w[1] and abs(int(v[2])-int(w[2])) <= 1:
            return False
    return True


def reachable(g, start):
    seen, todo = {start}, [start]
    while todo:
        for q in g[todo.pop()] - seen:
            seen.add(q)
            todo.append(q)
    return seen


def moves(g, p, opponent):
    options = g[p] - {opponent}
    if opponent in g[p]:
        dx, dy = ord(opponent[0])-ord(p[0]), int(opponent[1])-int(p[1])
        straight = neighbor(opponent, dx, dy)
        if straight in g[opponent]:
            options.add(straight)
        else:
            options |= g[opponent] & {neighbor(opponent, dy, dx), neighbor(opponent, -dy, -dx)}
    return options


def replay(history):
    pawns, stock, placed = ["e1", "e9"], [10, 10], set()
    for ply, action in enumerate(history):
        who = ply % 2
        if action[0] in "HV":
            assert stock[who] and compatible(action, placed), (ply, action)
            placed.add(action)
            stock[who] -= 1
            g = graph(placed)
            for p, goal in zip(pawns, (9, 1)):
                assert reachable(g, p) & GOALS[goal], (ply, p)
        else:
            assert action in moves(graph(placed), pawns[who], pawns[1-who]), (ply, action)
            pawns[who] = action
        assert pawns[0] not in GOALS[9] and pawns[1] not in GOALS[1]
    assert len(history) % 2 == 0 and pawns == ["b7", "b5"] and stock == [3, 2]
    return placed


if __name__ == "__main__":
    assert __debug__
    g = graph(CORE | {"Ha5"})
    assert {(u, v) for u in ROOM for v in g[u]-ROOM} == {("a8", "a9")}
    chain = ["b6", "b7", "b8", "a8", "a7", "a6"]
    assert all(g[u] & ROOM == {v for j, v in enumerate(chain) if abs(i-j) == 1}
               for i, u in enumerate(chain))
    report = json.loads((HERE / "frontier-vb7-c4-fourth-wall-ancestors-solve.json").read_bytes())
    case, = [r for r in report["results"] if r["name"] == "trap ancestor minus 6"]
    counts = Counter((p[0], move) for p, _, _, _, move in case["answer"]["rows"] if p[2] == "A")
    assert set(counts) == {("b7", "Ha5"), ("b7", "b8"), ("b8", "a8"), ("a8", "A-wins")}
    print("Certificate A rows:", counts)
    history = case["history"]
    assert history[49] == "Ha1"
    for substitute in ("Ha1", "Hh1", "Va8"):
        alt = history.copy()
        alt[49] = substitute
        layout = replay(alt)
        assert CORE <= layout and compatible("Ha5", layout)
        after = graph(layout | {"Ha5"})
        from_a = reachable(after, "b7")
        assert reachable(after, "b5") & GOALS[1]
        assert bool(from_a & GOALS[9]) == (substitute != "Va8")
        if substitute == "Va8":
            assert from_a == {"b6", "b7", "b8"}
        print(f"Half-turn 50 {substitute}: prefix legal, Ha5 route-legal = {bool(from_a & GOALS[9])}")
