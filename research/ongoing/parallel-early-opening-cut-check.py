"""Check the first-turn H(d,1) wall transpositions using only the board graph."""

from collections import deque
from itertools import product


FILES = "abcdefghi"
SLOTS = tuple(product("HV", FILES[:8], range(1, 9)))
CUT = ("H", "d", 1)
A_START = ("e", 1)
B_START = ("e", 9)
UNAVAILABLE = {("H", "c", 1), CUT, ("H", "e", 1), ("V", "d", 1)}


def edge(first, second):
    return tuple(sorted((first, second)))


def wall_edges(wall):
    axis, file, rank = wall
    east = FILES[FILES.index(file) + 1]
    if axis == "H":
        return {edge((x, rank), (x, rank + 1)) for x in (file, east)}
    return {edge((file, y), (east, y)) for y in (rank, rank + 1)}


def deleted_edges(walls):
    return set().union(*(wall_edges(wall) for wall in walls))


def compatible(wall, walls):
    return all(
        wall[1:] != other[1:] and wall_edges(wall).isdisjoint(wall_edges(other))
        for other in walls
    )


def neighbors(cell, blocked):
    file, rank = cell
    x = FILES.index(file)
    for next_x, next_rank in ((x - 1, rank), (x + 1, rank), (x, rank - 1), (x, rank + 1)):
        if 0 <= next_x < 9 and 1 <= next_rank <= 9:
            destination = (FILES[next_x], next_rank)
            if edge(cell, destination) not in blocked:
                yield destination


def walk(start, blocked):
    queue = deque([(start, 0)])
    seen = {start}
    while queue:
        cell, steps = queue.popleft()
        yield cell, steps
        for destination in neighbors(cell, blocked):
            if destination not in seen:
                seen.add(destination)
                queue.append((destination, steps + 1))


def distance(start, goal_rank, blocked):
    return next((steps for cell, steps in walk(start, blocked) if cell[1] == goal_rank), None)


def distances(walls, b_cell):
    blocked = deleted_edges(walls)
    return distance(A_START, 9, blocked), distance(b_cell, 1, blocked)


def legal_wall(wall, walls, b_cell):
    return compatible(wall, walls) and None not in distances((*walls, wall), b_cell)


def wall_name(wall):
    axis, file, rank = wall
    return f"{axis}({file},{rank})"


def matching(walls):
    def across(wall):
        axis, file, rank = wall
        return axis, FILES[(FILES.index(file) + 4) % 8], rank

    matches = {tuple(sorted((wall, across(wall)))) for wall in walls if across(wall) in walls}
    leftovers = walls.difference(wall for pair in matches for wall in pair)
    assert leftovers == {("H", "a", 1), ("H", "h", 1), ("H", "g", 1), ("V", "h", 1)}
    matches.update([
        (("H", "a", 1), ("H", "h", 1)),
        (("H", "g", 1), ("V", "h", 1)),
    ])
    assert sorted(wall for pair in matches for wall in pair) == sorted(walls)
    return sorted(matches)


def main():
    assert legal_wall(CUT, (), B_START)
    b_steps = sorted(neighbors(B_START, deleted_edges((CUT,))))
    assert b_steps == [("d", 9), ("e", 8), ("f", 9)]
    assert sorted(neighbors(A_START, deleted_edges((CUT,)))) == [("d", 1), ("f", 1)]
    # The pawns are far apart throughout the census, so no jump is possible.
    walls = {wall for wall in SLOTS if compatible(wall, (CUT,))}
    assert walls == set(SLOTS) - UNAVAILABLE
    pairs = matching(walls)
    assert len(walls) == 124 and len(pairs) == 62
    for first, second in pairs:
        assert compatible(first, (CUT, second))
        assert compatible(second, (CUT, first))
        graph = walk(A_START, deleted_edges((CUT, first, second)))
        assert sum(1 for _ in graph) == 81
    print(f"{len(walls)} legal wall replies in {len(pairs)} pairs, all triple-wall graphs connected")
    print("B's opening pawn replies: d9, e8, f9. A's pawn replies after each: d1, f1.")

    common_reply = ("H", "f", 2)
    for first, expected in [(("V", "d", 2), (10, 9)), (("V", "e", 2), (10, 10))]:
        assert legal_wall(first, (CUT,), B_START)
        before = distances((CUT, first), B_START)
        assert before == (9, 9)
        assert sorted(neighbors(A_START, deleted_edges((CUT, first)))) == [("d", 1), ("f", 1)]
        assert legal_wall(common_reply, (CUT, first), B_START)
        after = distances((CUT, first, common_reply), B_START)
        assert after == expected
        print(f"B {wall_name(first)}, A {wall_name(common_reply)}: {before} -> {after}")


if __name__ == "__main__":
    main()
