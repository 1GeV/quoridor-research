"""Recheck the roof pawn/pass certificates using signed edge requirements."""
from collections import Counter
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
REF = run_path(str(HERE / "frontier-verify.py"))
RULES = REF["rules"]
CELL, WALL = REF["parse_cell"], REF["parse_wall"]
EDGES = RULES["EDGES"]
DIRECTIONS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def square(point):
    return chr(96 + point[0]) + str(point[1])


def label(wall):
    return wall[0] + square(wall[1:])


def inside(point):
    return all(1 <= coordinate <= 9 for coordinate in point)


def edge(p, q):
    return RULES["edge"](p, q)


def templates(p, q):
    """Return destination -> (open edges, optional closed straight edge)."""
    result = {}

    def insert(dest, required, blocker=None):
        assert dest not in result
        result[dest] = frozenset(required), blocker

    for dx, dy in DIRECTIONS:
        adjacent = p[0] + dx, p[1] + dy
        if not inside(adjacent):
            continue
        entry = edge(p, adjacent)
        if adjacent != q:
            insert(adjacent, (entry,))
            continue
        straight = q[0] + dx, q[1] + dy
        blocker = edge(q, straight) if inside(straight) else None
        if blocker is not None:
            insert(straight, (entry, blocker))
        for sign in (-1, 1):
            diagonal = q[0] - sign * dy, q[1] + sign * dx
            if inside(diagonal):
                insert(diagonal, (entry, edge(q, diagonal)), blocker)
    return result


def destinations(move_templates, closed):
    return {dest for dest, (required, blocker) in move_templates.items()
            if required.isdisjoint(closed) and (blocker is None or blocker in closed)}


def replay(history):
    state = CELL("e1"), CELL("e9"), 0, (10, 10), ()
    for action in history:
        state = dict(REF["actions"](state, tuple_state))[action]
        assert isinstance(state, tuple)
    return state


def tuple_state(*args):
    return args


def check(proof, published):
    start_a, start_b, turn, stock, layout = replay(proof["history"])
    assert turn == 0 and stock == (4, 4)
    assert proof["position"] == [square(start_a), square(start_b), "A"]
    assert proof["fixedLayout"] == list(map(label, layout))
    assert proof["actualReservesAfterPrefix"] == list(stock)
    closed = REF["closed"](layout)
    slots = set(w for w in RULES["SLOTS"] if RULES["compatible"](w, layout))
    table = {}
    for (a, b, side), reserves, board, rank, choice in proof["rows"]:
        state = CELL(a), CELL(b), "AB".index(side)
        assert reserves == [0, 0] and board == proof["fixedLayout"]
        assert state not in table and type(rank) is int and rank > 0
        table[state] = rank, choice
    root = start_a, start_b, turn
    assert table[root][0] == proof["rootRank"]

    # Bottom-up suffix intersections. At A use the two open edges of the
    # selected template. At B exclude only single walls enabling a fresh gate.
    suffix = {}
    children = {}
    counts = Counter()
    for state in sorted(table, key=lambda s: table[s][0]):
        a, b, side = state
        rank, choice = table[state]
        assert a != b and a[1] != 9 and b[1] != 1
        p, q = (a, b) if side == 0 else (b, a)
        candidates = templates(p, q)
        legal = destinations(candidates, closed)
        assert legal == set(REF["movable"](p, q, closed))
        if side == 0:
            if choice == "A-wins":
                dest = min(z for z in legal if z[1] == 9)
            else:
                dest = CELL(choice)
            assert dest in legal and (dest[1] == 9) == (choice == "A-wins")
            required, _ = candidates[dest]
            allowed = {w for w in slots if EDGES[w].isdisjoint(required)}
            successors = [] if dest[1] == 9 else [(dest, b, 1)]
        else:
            assert choice is None and all(z[1] != 1 for z in legal)
            survivors = [(required, blocker) for dest, (required, blocker) in candidates.items()
                         if dest not in legal and required.isdisjoint(closed)
                         and blocker is not None]
            allowed = {w for w in slots if all(blocker not in EDGES[w]
                       or not required.isdisjoint(EDGES[w]) for required, blocker in survivors)}
            successors = [(a, b, 0)] + [(a, z, 0) for z in legal]
            counts.update(pawn=len(legal), passes=1)
        assert all(table[z][0] < rank for z in successors)
        for z in successors:
            allowed.intersection_update(suffix[z])
        children[state] = successors
        suffix[state] = allowed

    seen = set()
    pending = [root]
    while pending:
        state = pending.pop()
        if state not in seen:
            seen.add(state)
            pending.extend(children[state])
    assert seen == set(table)

    reported = {(CELL(a), CELL(b), "AB".index(side)): set(map(WALL, row["hidden_compatible"]))
                for row in published["nodes"] for a, b, side in [row["state"]]}
    assert set(reported) == {s for s in table if s[2] == 1}
    for a, b, side in reported:
        assert reported[(a, b, side)] == suffix[a, b, 0]
    uniform = set.intersection(*(suffix[a, b, 0] for a, b, _ in reported))
    assert uniform == set(map(WALL, published["uniform_hidden_labels"]))

    first = children[root][0]
    a, b, side = first
    first_slots = {WALL(name) for name, _ in REF["actions"]((*first, stock, layout), tuple_state)
                   if name[0] in "HV"}
    assert sorted(map(label, first_slots - suffix[a, b, 0])) == sorted(
        published["after_first_A_move"]["visible_labels"])

    # The direct local mask is maximal for the stated move-preservation test.
    # The suffix mask includes every reachable descendant of the virtual pass.
    return {"case": proof["name"], "rank": table[root][0], "positions": len(table),
            "B_pass_edges": counts["passes"], "B_pawn_edges": counts["pawn"],
            "uniform_compatible": len(uniform),
            "first_B_turn": {"pawn_pair": [square(a), square(b)],
                             "legal_walls": len(first_slots),
                             "suffix_safe": len(first_slots & suffix[a, b, 0]),
                             "uniform_safe": len(first_slots & uniform),
                             "outside_suffix": sorted(map(label, first_slots - suffix[a, b, 0])),
                             "outside_uniform": sorted(map(label, first_slots - uniform))}}


def diagonal_regression():
    common = ["e2", "d9", "e3", "d8", "e4", "c8", "e5", "d8", "e6", "c8",
              "e7", "d8", "Hc8"]
    before = replay(common + ["Ha1", "e8"])
    after = replay(common + ["Ve7", "e8"])
    assert before[:4] == after[:4] == (CELL("e8"), CELL("d8"), 1, (9, 9))
    moves_before = set(REF["movable"](before[1], before[0], REF["closed"](before[4])))
    moves_after = set(REF["movable"](after[1], after[0], REF["closed"](after[4])))
    assert CELL("f8") in moves_before and CELL("f8") not in moves_after
    assert CELL("e9") in moves_after and CELL("e9") not in moves_before
    assert EDGES[WALL("Ve7")].isdisjoint({edge(CELL("d8"), CELL("e8")),
                                          edge(CELL("e8"), CELL("e9"))})
    return {"common_history": common, "compared_suffixes": [["Ha1", "e8"], ["Ve7", "e8"]],
            "pawn_pair": ["e8", "d8"], "B_straight_lost": "f8", "B_diagonal_added": "e9"}


def main():
    assert not sys.flags.optimize
    source = json.loads((HERE / "roof-vc8-hidden-wall-pass-certificates.json").read_text(encoding="utf-8-sig"))
    masks = json.loads((HERE / "roof-vc8-suffix-wall-masks.json").read_text(encoding="utf-8-sig"))
    assert len(masks) == len(source["results"]) == 6
    reports = []
    for proof, mask in zip(source["results"], masks, strict=True):
        assert proof["name"] == mask["case"]
        reports.append(check(proof, mask))
    # Enumerating all ordered pawn pairs checks the unique-template assertion,
    # including the corners and the cases of diagonals enabled by the boundary.
    all_cells = [(x, y) for x in range(1, 10) for y in range(1, 10)]
    total = sum(len(templates(p, q)) for p in all_cells for q in all_cells if p != q)
    result = {"ordered_pairs_checked": 81 * 80, "unique_templates_checked": total,
              "diagonal_regression": diagonal_regression(), "reports": reports}
    (HERE / "85-wall-mask-verification.json").write_text(
        json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
