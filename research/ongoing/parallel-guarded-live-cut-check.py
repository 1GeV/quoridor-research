"""Replay the guarded Kepler branches and certify their short A wins."""

from collections import deque
from dataclasses import dataclass
from functools import cache
import json
from pathlib import Path


FILES = "abcdefghi"
CELLS = tuple(x + str(y) for x in FILES for y in range(1, 10))
SLOTS = tuple(k + p for k in "VH" for p in CELLS if p[0] != "i" and p[1] != "9")
GOALS = ("9", "1")
CENTER = tuple("e" + str(y) for y in range(1, 10))


def vector(p):
    return FILES.index(p[0]), int(p[1])


def cell(x, y):
    return FILES[x] + str(y) if 0 <= x < 9 and 1 <= y <= 9 else None


def edge(p, q):
    return tuple(sorted((p, q)))


def wall_edges(wall):
    x, y = vector(wall[1:])
    if wall[0] == "H":
        return {edge(cell(i, y), cell(i, y + 1)) for i in (x, x + 1)}
    return {edge(cell(x, j), cell(x + 1, j)) for j in (y, y + 1)}


EDGES = {wall: wall_edges(wall) for wall in SLOTS}


def compatible(wall, walls):
    return all(wall[1:] != other[1:] and not EDGES[wall] & EDGES[other] for other in walls)


@cache
def board(walls):
    closed = set().union(*(EDGES[wall] for wall in walls))
    result = {}
    for p in CELLS:
        x, y = vector(p)
        adjacent = (cell(x - 1, y), cell(x + 1, y), cell(x, y - 1), cell(x, y + 1))
        result[p] = {q for q in adjacent if q and edge(p, q) not in closed}
    return result


@cache
def distances(walls, goal):
    adjacent = board(walls)
    result = {p: 0 for p in CELLS if p[1] == goal}
    queue = deque(result)
    while queue:
        p = queue.popleft()
        for q in adjacent[p] - result.keys():
            result[q] = result[p] + 1
            queue.append(q)
    return result


def pawn_moves(pawn, opponent, walls):
    adjacent = board(walls)
    moves = {q: "step" for q in adjacent[pawn] - {opponent}}
    if opponent in adjacent[pawn]:
        x, y = vector(pawn)
        ox, oy = vector(opponent)
        straight = cell(2 * ox - x, 2 * oy - y)
        if straight in adjacent[opponent]:
            moves[straight] = "straight jump"
        else:
            for q in adjacent[opponent] - {pawn}:
                moves[q] = "diagonal jump"
    return moves


def route(walls, cells, goal):
    assert cells[-1][1] == goal
    adjacent = board(walls)
    assert all(q in adjacent[p] for p, q in zip(cells, cells[1:])), (walls, cells)


@dataclass(frozen=True)
class Position:
    pawns: tuple = ("e1", "e9")
    walls: tuple = ()
    reserves: tuple = (10, 10)
    half_turn: int = 0

    @property
    def player(self):
        return self.half_turn % 2

    def legal_wall(self, wall):
        if not self.reserves[self.player] or not compatible(wall, self.walls):
            return False
        layout = (*self.walls, wall)
        return all(p in distances(layout, goal) for p, goal in zip(self.pawns, GOALS))

    def play(self, action, kind="step"):
        assert all(p[1] != g for p, g in zip(self.pawns, GOALS))
        pawns, walls, reserves = list(self.pawns), self.walls, list(self.reserves)
        if action in EDGES:
            assert self.legal_wall(action), (self, action)
            walls = (*walls, action)
            reserves[self.player] -= 1
        else:
            actual = pawn_moves(pawns[self.player], pawns[1 - self.player], walls)
            assert actual.get(action) == kind, (self, action, actual)
            pawns[self.player] = action
        assert all(p in distances(walls, g) for p, g in zip(pawns, GOALS))
        return Position(tuple(pawns), walls, tuple(reserves), self.half_turn + 1)


ORIGINAL_A = ("Hc6", "Hf6", "Hc7", "Hf7", "Hc8", "Hf8", "Vb1", "Vb3")
DIRECT_B = ("Va5", "Va7", "Vh1", "Vh3", "Vh5", "Vh7")
LEX_B = ("Va1", "Va3", "Va5", "Va7", "Vb3", "Vb5")
GUARDS = ("Vd1", "Hc1", "Ve1", "Hf1")
ENDPOINT_ATTACKS = ("Hd1", "He1")
UP = ("e6", "e7", "e8", "e9")
RIGHT = ("e3", "f3", "f2", "f1")
RIGHT_VIA_E = ("e3", "f3", "f2", "e2", "e1")
EXTENDED = ("f3", "g3", "h3", "h2", "h1")


def legal_verticals(position):
    return (wall for wall in SLOTS if wall[0] == "V" and position.legal_wall(wall))


def protect_endpoint(second):
    policy_file = Path(__file__).with_name("31-endpoint-guard-check.json")
    policy = {
        row["firstA"]: row["chosenFirstReply"]
        for row in json.loads(policy_file.read_text(encoding="utf-8"))["policy"]
    }
    first_b = policy["Hc6"]
    assert first_b == "Vd1"
    position = Position().play("Hc6").play(first_b).play("Hf6")
    answers = [
        wall for wall in GUARDS
        if position.legal_wall(wall)
        and all(not compatible(attack, (*position.walls, wall)) for attack in ENDPOINT_ATTACKS)
    ]
    assert answers == ["Ve1", "Hf1"]
    position = position.play(second)
    route(position.walls, CENTER, "9")
    route(position.walls, CENTER[::-1], "1")
    return position


def wall_rounds(second, lex):
    position = protect_endpoint(second)
    if lex:
        a_walls = (*ORIGINAL_A[2:7], "Vh7")
    else:
        alternative = position.play("Hc7").play("Vf7")
        assert alternative.half_turn == 6 and not alternative.legal_wall("Hf7")
        route(alternative.walls, CENTER, "9")
        route(alternative.walls, CENTER[::-1], "1")
        a_walls = ORIGINAL_A[2:]

    for a, b in zip(a_walls, LEX_B if lex else DIRECT_B, strict=True):
        if lex and position.half_turn == 14:
            # The lexicographic reply on turn 14 took A's original eighth wall.
            assert position.walls[-1] == "Vb3" and not position.legal_wall("Vb3")
        position = position.play(a)
        if lex:
            assert next(legal_verticals(position)) == b
        position = position.play(b)
        route(position.walls, CENTER, "9")
        route(position.walls, CENTER[::-1], "1")
    assert position.half_turn == 16
    return position


def live_cut(second, lex):
    position = wall_rounds(second, lex)
    for a, b in zip(CENTER[1:6], ("e8", "e7", "e6", "e4", "e3"), strict=True):
        position = position.play(a).play(b, "straight jump" if b == "e4" else "step")
    assert (position.half_turn, position.pawns, position.reserves) == (26, ("e6", "e3"), (2, 2))
    position = position.play("Hd2")
    assert (position.half_turn, position.reserves) == (27, (1, 2))
    assert {r for r in range(1, 9) if CENTER[r] not in board(position.walls)[CENTER[r-1]]} == {2}
    assert all(not compatible(attack, position.walls) for attack in ENDPOINT_ATTACKS)
    for gap in (6, 7, 8):
        assert all(not compatible(k + str(gap), position.walls) for k in ("Hd", "He"))
    route(position.walls, UP, "9")
    b_route = RIGHT if second == "Ve1" else RIGHT_VIA_E
    route(position.walls, b_route, "1")
    assert distances(position.walls, "1")["e3"] == len(b_route) - 1
    # Time the shortest B line during a plain A sprint.
    sprint = position
    for b, a in zip(b_route[1:], UP[1:]):
        sprint = sprint.play(b)
        if b[1] == "1":
            break
        sprint = sprint.play(a)
    assert (sprint.half_turn, sprint.pawns) == (
        (32, ("e8", "f1")) if second == "Ve1" else (33, ("e9", "e2"))
    )
    return position


def row_separated(a, b):
    assert int(a[1]) - int(b[1]) >= 2, (a, b)


def verify_sprint(position):
    """Check every remaining B pawn cell, granting B arbitrary wall waits."""
    assert position.pawns[0] == "e6"
    # Freeze actual walls. Added B walls can only remove ordinary moves.
    walls = position.walls
    reachable_b = {position.pawns[1]}
    half_turn = position.half_turn

    def step_or_wait(cells, a):
        next_b = set(cells)
        for b in cells:
            row_separated(a, b)
            moves = pawn_moves(b, a, walls)
            assert moves.keys() == board(walls)[b] and set(moves.values()) == {"step"}
            next_b.update(moves)
        return next_b

    if position.player == 1:  # B2 follows the extension on A1.
        reachable_b = step_or_wait(reachable_b, "e6")
        half_turn += 1
    for a, following in zip(UP, UP[1:]):
        for b in reachable_b:
            row_separated(a, b)
            assert b[1] != "1" and b in distances(walls, "1")
            assert pawn_moves(a, b, walls).get(following) == "step"
        half_turn += 1
        if following[1] == "9":
            return half_turn
        reachable_b = step_or_wait(reachable_b, following)
        half_turn += 1
    raise AssertionError("A's route failed to finish")



def verify_replies(cut, extend_on_right):
    a, b = cut.pawns
    row_separated(a, b)
    moves = pawn_moves(b, a, cut.walls)
    assert moves == {"d3": "step", "f3": "step", "e4": "step"}
    walls = [wall for wall in SLOTS if cut.legal_wall(wall)]
    finishes = set()
    for reply in (*moves, *walls):
        position = cut.play(reply)
        if reply == "f3" and extend_on_right:
            position = position.play("Hf2")
            assert (position.half_turn, position.reserves) == (29, (0, 2))
            route(position.walls, EXTENDED, "1")
            assert distances(position.walls, "1")["f3"] == 4
        route(position.walls, UP, "9")
        finish = verify_sprint(position)
        assert finish == (35 if reply == "f3" and extend_on_right else 33)
        finishes.add(finish)
    return {"B1_pawn_moves": len(moves), "B1_walls": len(walls), "A_finish_turns": sorted(finishes)}


def main():
    for lex in (False, True):
        for second in ("Ve1", "Hf1"):
            cut = live_cut(second, lex)
            result = verify_replies(cut, extend_on_right=True)
            print("lexicographic repair" if lex else "direct", second, result)
            if second == "Hf1":
                print("  with no extension", verify_replies(cut, extend_on_right=False))


if __name__ == "__main__":
    main()
