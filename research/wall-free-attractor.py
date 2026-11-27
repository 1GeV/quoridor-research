"""Exact attractor computation for an empty 9x9 wall layout and zero reserve walls."""
from collections import Counter, defaultdict, deque
from hashlib import sha256
from json import dumps
from pathlib import Path

SIZE = 9
GOALS = (0, SIZE - 1)
DIRECTIONS = ((1, 0), (-1, 0), (0, 1), (0, -1))
TERMINAL = ("red arrived", "blue arrived")


def neighbor(cell, direction):
    row, col = divmod(cell, SIZE)
    dr, dc = direction
    row, col = row + dr, col + dc
    if 0 <= row < SIZE and 0 <= col < SIZE:
        return row * SIZE + col
    return None


def destinations(own, other):
    for dr, dc in DIRECTIONS:
        adjacent = neighbor(own, (dr, dc))
        if adjacent is None:
            continue
        if adjacent != other:
            yield adjacent
            continue
        straight = neighbor(other, (dr, dc))
        if straight is not None:
            yield straight
            continue
        for perpendicular in ((dc, dr), (-dc, -dr)):
            diagonal = neighbor(other, perpendicular)
            if diagonal is not None:
                yield diagonal


def graph():
    edges = {}
    serialized = []
    for red in range(SIZE ** 2):
        if red // SIZE == GOALS[0]:
            continue
        for blue in range(SIZE ** 2):
            if red == blue or blue // SIZE == GOALS[1]:
                continue
            for turn in range(2):
                state = (red, blue, turn)
                own, other = (red, blue) if turn == 0 else (blue, red)
                moves = sorted(destinations(own, other))
                assert len(moves) == len(set(moves)) and moves
                serialized.append(f"{red},{blue},{turn}:" + ",".join(map(str, moves)) + "\n")
                children = []
                for move in moves:
                    if move // SIZE == GOALS[turn]:
                        children.append(TERMINAL[turn])
                    else:
                        children.append((move, blue, 1) if turn == 0 else (red, move, 0))
                edges[state] = tuple(dict.fromkeys(children))
    return edges, sha256("".join(serialized).encode("ascii")).hexdigest()


def solve(edges):
    predecessors = defaultdict(list)
    for state, children in edges.items():
        for child in children:
            predecessors[child].append(state)
    assert set(predecessors) <= set(edges) | set(TERMINAL)

    solved = {stop: (turn, 0) for turn, stop in enumerate(TERMINAL)}
    remaining = {state: len(children) for state, children in edges.items()}
    queue = deque(TERMINAL)
    while queue:
        child = queue.popleft()
        winner, length = solved[child]
        for state in predecessors[child]:
            if state in solved:
                continue
            remaining[state] -= 1
            if state[2] == winner or remaining[state] == 0:
                solved[state] = winner, length + 1
                queue.append(state)
    return solved


def verify(edges, solved):
    for state, children in edges.items():
        turn = state[2]
        winning = [solved[child][1] for child in children
                   if child in solved and solved[child][0] == turn]
        if winning:
            expected = (turn, min(winning) + 1)
        elif any(child not in solved for child in children):
            expected = None
        else:
            expected = (1 - turn, max(solved[child][1] for child in children) + 1)
        assert solved.get(state) == expected, state


def square(cell):
    return chr(ord("a") + cell % SIZE) + str(cell // SIZE + 1)


def state_label(state):
    return {"red": square(state[0]), "blue": square(state[1]),
            "next": ("red", "blue")[state[2]]}


def main():
    edges, digest = graph()
    solved = solve(edges)
    verify(edges, solved)
    assert len(edges) == 10_242
    counts = Counter(solved[state][0] if state in solved else "draw" for state in edges)
    assert counts[0] == counts[1]
    longest = max(solved[state][1] for state in edges if state in solved)
    opening = (76, 4, 0)
    result = solved.get(opening)
    report = {
        "variant": "9x9, no placed walls, no reserve walls, no repetition adjudication",
        "moveTableSha256": digest,
        "nonterminalStates": len(edges),
        "redWin": counts[0],
        "blueWin": counts[1],
        "draw": counts["draw"],
        "opening": {"winner": ("red", "blue")[result[0]], "plies": result[1]} if result else "draw",
        "maxWinPlies": longest,
        "maxWinExample": state_label(next(state for state in edges
                                         if state in solved and solved[state][1] == longest)),
        "drawExample": next((state_label(state) for state in edges if state not in solved), None),
    }
    Path(__file__).with_name("wall-free-report.json").write_text(dumps(report, indent=2) + "\n",
                                                                 encoding="utf-8")
    print(dumps(report, indent=2))


if __name__ == "__main__":
    main()
