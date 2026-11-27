"""Verify local full-rule policies while B has one wall left."""
from collections import Counter, defaultdict
from functools import lru_cache
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
FIXED = run_path(str(HERE / "190-verify-d6-two-wall-ranked-policies.py"))
SPENT = FIXED["FRONTIER"]
DIRECT = SPENT["DIRECT"]
ACTIONS, load, RULES, encode, decode, WIN_A = (
    FIXED[key] for key in ("ACTIONS", "load", "RULES", "encode", "decode", "LIVE_STATES")
)
CELL, NAME, REPLAY = (DIRECT[key] for key in ("CELL", "NAME", "REPLAY"))
OUT = HERE / "191-d6-one-wall-ranked-check.json"


def position_index(state):
    return encode(*state[:3])


def get_rows(rows):
    output = {}
    for number, rank, choice in rows:
        assert type(number) is int and type(rank) is int and rank > 0
        assert number not in output
        output[number] = (rank, choice)
    return output


def fixtures(data):
    history = data["history"]
    root = REPLAY(history)
    assert len(history) == 44 and root[:4] == (CELL("d5"), CELL("g4"), 0, (3, 2))
    families = defaultdict(dict)
    witnesses = defaultdict(list)
    for order, prefix in data["second_ply_blockers"].items():
        first, second = order.split("/")
        if (first[0] in "HV") == (second[0] in "HV"):
            continue
        assert prefix == history + ["d6", first, "e6", second]
        wall, pawn = (first, second) if first[0] in "HV" else (second, first)
        state = REPLAY(prefix)
        assert state[:4] == (CELL("e6"), CELL(pawn), 0, (3, 1))
        assert DIRECT["ordinary"](state, "e5") is None
        assert families[wall].setdefault(pawn, state) == state
        witnesses[(wall, pawn)].append(order)
    assert set(families) == {"Hd5", "He5"}
    for wall, family in families.items():
        assert set(family) == {"f4", "g3", "g5", "h4"}
        for pawn in family:
            assert sorted(witnesses[wall, pawn]) == sorted([f"{wall}/{pawn}", f"{pawn}/{wall}"])
    assert data["first_ply_blockers"] == {"Vd6": history + ["d6", "Vd6"]}
    state = REPLAY(data["first_ply_blockers"]["Vd6"])
    assert state[:4] == (CELL("d6"), CELL("g4"), 0, (3, 1))
    assert DIRECT["ordinary"](state, "e6") is None
    families["Vd6"]["g4"] = state
    return families


def pawn_children(number, board, closed):
    a, b, side = decode(number)
    assert a != b and a[1] != 9 and b[1] != 1
    assert a in RULES["goal_component"](board, 9)
    assert b in RULES["goal_component"](board, 1)
    targets = RULES["movable"]((a, b)[side], (b, a)[side], closed)
    assert targets
    if side == 0:
        return {WIN_A if q[1] == 9 else encode(q, b, 1) for q in targets}
    return {WIN_A + 1 if q[1] == 1 else encode(a, q, 0) for q in targets}


def walk(board, rows, roots, counts, exits=None):
    rows = get_rows(rows)
    closed = RULES["closed"](board)

    @lru_cache(maxsize=None)
    def visit(number):
        rank, choice = rows[number]
        children = pawn_children(number, board, closed)
        if not number & 1:
            assert type(choice) is int and choice in children
            children = {choice}
        else:
            assert choice is None
        bounds = []
        for child in children:
            if child == WIN_A:
                bounds.append(1)
            else:
                assert child < WIN_A and rows[child][0] < rank
                bounds.append(1 + visit(child))
        counts["pawn_edges"] += len(children)
        if exits is not None and number & 1:
            bounds.extend(exits(number))
        return max(bounds)

    values = {root: visit(root) for root in roots}
    assert visit.cache_info().currsize == len(rows)
    counts["states"] += len(rows)
    return values


def verify_case(family, policy, counts):
    states = list(family.values())
    board = states[0][4]
    assert all(state[4] == board for state in states)
    requests = defaultdict(dict)

    def collect(number):
        a, b, _ = decode(number)
        for (o, x, y), child_board in RULES["wall_layouts"](board):
            if a not in RULES["goal_component"](child_board, 9):
                continue
            if b not in RULES["goal_component"](child_board, 1):
                continue
            wall = o + chr(96 + x) + str(y)
            assert requests[wall].setdefault(number, child_board) == child_board
            counts["wall_edges"] += 1
        return ()

    roots = [position_index(state) for state in states]
    walk(board, policy["rows"], roots, counts, collect)
    assert requests.keys() == policy["after"].keys()
    wall_values = defaultdict(list)
    for wall, positions in requests.items():
        child_boards = set(positions.values())
        assert len(child_boards) == 1
        child_board = child_boards.pop()
        leaf = policy["after"][wall]
        repairs = set(leaf["repairRoots"])
        assert len(repairs) == len(leaf["repairRoots"]) and repairs <= positions.keys()
        direct = {number - 1 for number in positions if number not in repairs}
        values = walk(child_board, leaf["direct"], direct, counts)
        for number, distance in values.items():
            wall_values[number + 1].append(1 + distance)
        if repairs:
            repaired_boards = set()
            for number in repairs:
                a, b, _ = decode(number)
                state = (a, b, 0, (3, 0), child_board)
                repaired = ACTIONS(state)["Va7"]
                assert repaired[:4] == (a, b, 1, (2, 0))
                repaired_boards.add(repaired[4])
            assert len(repaired_boards) == 1
            values = walk(repaired_boards.pop(), leaf["repaired"], repairs, counts)
            for number, distance in values.items():
                wall_values[number].append(2 + distance)
        else:
            assert not leaf["repaired"]
        counts["repair_edges"] += len(repairs)

    values = walk(board, policy["rows"], roots, Counter(), lambda n: wall_values[n])
    return {pawn: values[position_index(state)] for pawn, state in sorted(family.items())}


def verify():
    data = load(DIRECT["OUT"].name)
    cert = load("191-d6-one-wall-ranked-policies.json")
    assert cert["history"] == data["history"]
    expected = fixtures(data)
    assert cert["cases"].keys() == expected.keys()
    totals, delays = {}, {}
    for key, family in sorted(expected.items()):
        counts = Counter()
        delays[key] = verify_case(family, cert["cases"][key], counts)
        totals[key] = dict(counts)
    deadlines = {key: {pawn: delay + (46 if key == "Vd6" else 48)
                       for pawn, delay in cases.items()}
                 for key, cases in delays.items()}
    return {"history": data["history"], "deadlines": deadlines, "counts": totals,
            "latest_finish": max(d for cases in deadlines.values() for d in cases.values())}


def main():
    assert sys.flags.optimize == 0
    result = verify()
    if sys.argv[1:] == ["--record"]:
        OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    else:
        assert not sys.argv[1:] and load(OUT.name) == result
    print("All nine full-rule A wins verified", result["deadlines"])
    print("Policy replay totals", result["counts"])


if __name__ == "__main__":
    main()
