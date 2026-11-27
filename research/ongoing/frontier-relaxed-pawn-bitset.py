"""Exact cooperative reach in the stay/priority-free pawn relaxation."""
from functools import lru_cache
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
RULES = run_path(str(HERE / "frontier-verify.py"))
ADJ = RULES["NEIGHBORS"]
edge, closed = RULES["edge"], RULES["closed"]
CELLS = tuple((column, row) for row in range(1, 10) for column in range(1, 10))
INDEX = {cell: i for i, cell in enumerate(CELLS)}
BITS = tuple(1 << i for i in range(81))
B_GOAL = (1 << 9) - 1
SHIFTS = (1, -1, 9, -9)


@lru_cache(maxsize=2048)
def geometry(board):
    blocked = closed(board)
    masks = [0] * len(SHIFTS)
    neighbors = []
    for i, node in enumerate(CELLS):
        targets = tuple(INDEX[p] for p in ADJ[node] if edge(node, p) not in blocked)
        for j in targets:
            masks[SHIFTS.index(j - i)] |= BITS[i]
        neighbors.append((targets, sum(BITS[j] for j in targets)))
    return neighbors, masks


def reachable(state, horizon):
    start_a, start_b, turn, _, board = state
    neighbors, masks = geometry(board)
    pawns = {INDEX[start_a]: BITS[INDEX[start_b]]}
    for _ in range(horizon):
        if not pawns:
            break
        nxt = {}
        if turn == 0:
            for a, b in pawns.items():
                nxt[a] = nxt.get(a, 0) | b  # A stays
                for near in neighbors[a][0]:
                    ordinary = b & ~BITS[near]
                    if ordinary:
                        if near >= 72:
                            return True
                        nxt[near] = nxt.get(near, 0) | ordinary
                    if b & BITS[near]:
                        for land in neighbors[near][0]:
                            if land == a:
                                continue
                            if land >= 72:
                                return True
                            nxt[land] = nxt.get(land, 0) | BITS[near]
        else:
            for a, b in pawns.items():
                rt, lt, up, down = masks
                possibilities = b | ((b & rt) << 1) | ((b & lt) >> 1)
                possibilities |= ((b & up) << 9) | ((b & down) >> 9)
                # To hop over A, B must start in an open neighbor of A.
                # A hop can use any other open neighbor as its landing.
                contacts = b & neighbors[a][1]
                if contacts:
                    exclude = contacts if contacts.bit_count() == 1 else 0
                    possibilities |= neighbors[a][1] & ~exclude
                possibilities &= ~(BITS[a] | B_GOAL)
                if possibilities:
                    nxt[a] = possibilities
        pawns = nxt
        turn ^= 1
    return False
