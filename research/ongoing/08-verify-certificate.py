"""Check a fixed strategy of the second player using independent grid rules."""
from collections import deque
from functools import cache
from hashlib import sha256
from json import dumps, loads
from pathlib import Path

SIZE = 9
CELL_COUNT = 81
START_A, START_B = (4, 76)
DIRECTIONS = ((0, 1), (0, -1), (1, 0), (-1, 0))

def require(condition, message):
    if not condition:
        raise ValueError(message)

def neighbor(cell, direction):
    row, col = divmod(cell, SIZE)
    row += direction[0]
    col += direction[1]
    return row * SIZE + col if 0 <= row < SIZE and 0 <= col < SIZE else None

NEIGHBORS = tuple(tuple(neighbor(p, d) for d in DIRECTIONS) for p in range(CELL_COUNT))
PERPENDICULAR = ((2, 3), (2, 3), (0, 1), (0, 1))

def edge(p, q):
    return (p, q) if p < q else (q, p)

def make_wall(index):
    anchor, orientation = divmod(index, 2)
    row, col = divmod(anchor, 8)
    start = 9 * row + col
    if orientation == 0:
        return (row, col, frozenset(((start, start + 9), (start + 1, start + 10))))
    return (row, col, frozenset(((start, start + 1), (start + 9, start + 10))))

WALLS = tuple(map(make_wall, range(128)))
CONFLICT = tuple(frozenset(other for other, (row, col, edges) in enumerate(WALLS)
    if (row, col) == current[:2] or not edges.isdisjoint(current[2])) for current in WALLS)

@cache
def layout(placed):
    blocked = frozenset().union(*(WALLS[w][2] for w in placed))
    go = tuple(tuple(q if q is not None and edge(p, q) not in blocked else None
        for q in NEIGHBORS[p]) for p in range(CELL_COUNT))
    def flood(goal):
        pending = deque(range(goal * SIZE, goal * SIZE + SIZE))
        seen = set(pending)
        while pending:
            for adjacent in go[pending.popleft()]:
                if adjacent is not None and adjacent not in seen:
                    pending.append(adjacent)
                    seen.add(adjacent)
        return frozenset(seen)
    return go, flood(8), flood(0)

@cache
def allowed_extensions(placed):
    if len(placed) == 2:
        return ()
    conflicts = frozenset().union(*(CONFLICT[w] for w in placed))
    return tuple((w, layout(tuple(sorted((*placed, w))))[1:])
        for w in range(128) if w not in conflicts)

def pawn_moves(go, active, inactive):
    for direction, adjacent in enumerate(go[active]):
        if adjacent is None:
            continue
        if adjacent != inactive:
            yield adjacent
        elif go[inactive][direction] is not None:
            yield go[inactive][direction]
        else:
            for side in PERPENDICULAR[direction]:
                if go[inactive][side] is not None:
                    yield go[inactive][side]

def pack(a, b, turn):
    return 2 * (a * CELL_COUNT + b) + turn

def valid_row(row, index):
    require(isinstance(row, list) and len(row) == 5, f"bad row shape at {index}")
    require(all(type(x) is int for x in row), f"non-integer field at {index}")
    state, a_wall, b_wall, bound, move = row
    require(0 <= state < 2 * CELL_COUNT**2 and -1 <= min(a_wall, b_wall)
        and max(a_wall, b_wall) < 128 and bound > 0, f"bad field at {index}")
    require(-2 <= move < 81 + 128, f"bad move at {index}")

def validate(matrix, root, fixed_end):
    records = {}
    for index, row in enumerate(matrix):
        valid_row(row, index)
        state, a_wall, b_wall, bound, move = row
        key = (state, a_wall, b_wall)
        require(key not in records, f"duplicate row for {key}")
        records[key] = (bound, move)
    require(root in records and records[root][0] == fixed_end, 'root bound differs')
    seen = {root}
    pending = [root]
    counted = [0, 0, 0, 0]  # A pawn, A wall, B pawn, B wall
    reached_goal = 0

    for here in pending:
        position, a_wall, b_wall = here
        quotient, turn = divmod(position, 2)
        a, b = divmod(quotient, CELL_COUNT)
        placed = tuple(sorted(w for w in (a_wall, b_wall) if w >= 0))
        require(a < 72 and b >= 9 and a != b, f"bad pawns at {here}")
        require(len(placed) < 2 or placed[1] not in CONFLICT[placed[0]], f"bad walls at {here}")
        go, a_goal, b_goal = layout(placed)
        require(a in a_goal and b in b_goal, f"missing path at {here}")
        rank, move = records[here]

        def follow(child, counter):
            require(child in records, f"missing child {child} from {here}")
            require(records[child][0] < rank, f"rank failed at {here} -> {child}")
            counted[counter] += 1
            if child not in seen:
                seen.add(child)
                pending.append(child)

        if turn == 0:
            require(move == -1, f"A must have all moves checked at {here}")
            for destination in pawn_moves(go, a, b):
                require(destination < 72, f"A has a terminal winning move at {here}")
                follow((pack(destination, b, 1), a_wall, b_wall), 0)
            if a_wall == -1:
                for w, (new_a, new_b) in allowed_extensions(placed):
                    if a in new_a and b in new_b:
                        follow((position ^ 1, w, b_wall), 1)
        elif move == -2:
            require(any(q < 9 for q in pawn_moves(go, b, a)), f"B has no terminal move at {here}")
            reached_goal += 1
        elif 0 <= move < 81:
            require(move >= 9 and move in pawn_moves(go, b, a), f"illegal B move at {here}")
            follow((pack(a, move, 0), a_wall, b_wall), 2)
        else:
            require(b_wall == -1 and move >= 81, f"illegal B wall use at {here}")
            wall = move - 81
            require(any(w == wall and a in new_a and b in new_b
                for w, (new_a, new_b) in allowed_extensions(placed)), f"illegal B wall at {here}")
            follow((position ^ 1, a_wall, wall), 3)
    require(len(seen) == len(records), 'certificate has unreachable rows')
    require(reached_goal > 0, 'certificate has no B terminal actions')
    return {'reachable_rows': len(seen), 'checked_edges_by_player_and_kind': counted,
        'terminal_B_moves': reached_goal, 'proved_upper_bound_half_turns': fixed_end}

def main():
    path = Path(__file__).with_name('08-one-wall-each-certificate.json')
    raw = path.read_bytes()
    certificate = loads(raw)
    root = (pack(START_A, START_B, 0), -1, -1)
    require(certificate['inventories'] == [1, 1] and certificate['winner'] == 'B'
        and certificate['root'] == list(root), 'wrong puzzle')
    summary = validate(certificate['rows'], root, certificate['upperBoundHalfTurns'])
    summary['sha256'] = sha256(raw).hexdigest()
    summary['scope'] = '9x9 initially empty, one reserve wall per player'
    print(dumps(summary, indent=2))

if __name__ == '__main__':
    main()

