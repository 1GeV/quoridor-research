"""Replay a sliced pawn-only win independently under the complete defender rules."""
import argparse
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
REF = run_path(str(HERE / "frontier-verify.py"))
WIDTH = 9
CELLS = WIDTH ** 2
TERMINAL_A = 2 * CELLS ** 2
MARK_A = "A-wins"
MARK_B = "B-wins"
WALL_ID, CELL, ACTIONS = (REF[key] for key in ("wall_index", "parse_cell", "actions"))


def identity(*fields):
    return fields


def to_cell(index):
    return index % WIDTH + 1, index // WIDTH + 1


def index_of(state):
    a, b, turn, _, _ = state
    a_index = (a[1] - 1) * WIDTH + a[0] - 1
    b_index = (b[1] - 1) * WIDTH + b[0] - 1
    return 2 * (a_index * CELLS + b_index) + turn


def key_of(state, old_walls):
    return (index_of(state), state[3][1],
            tuple(sorted(WALL_ID(wall) for wall in set(state[4]) - old_walls)))


def verify(source):
    # Rebuild the published history with unmodified stocks before specializing.
    state = CELL("e1"), CELL("e9"), 0, (10, 10), ()
    for action in source["history"]:
        state = dict(ACTIONS(state, identity))[action]
    assert list(state[3]) == source["actualStock"]
    pawn_names = [chr(96 + cell[0]) + str(cell[1]) for cell in state[:2]]
    assert source["position"] == [*pawn_names, "AB"[state[2]]]
    old_walls = frozenset(state[4])
    cert = source["certificate"]
    declared_stock = cert["rootStock"]
    assert declared_stock > 0 and declared_stock <= state[3][1]
    root = (*state[:3], (0, declared_stock), state[4])
    rank_scale = cert["rankScale"]
    rows = {}
    for index, stock, raw_layout, rank, choice in cert["rows"]:
        assert type(index) is int and 0 <= index < TERMINAL_A
        assert type(stock) is int and 0 <= stock <= declared_stock
        assert type(rank) is int and 1 <= rank - stock * rank_scale < rank_scale
        layout = tuple(raw_layout)
        assert len(layout) == len(set(layout)) == declared_stock - stock
        assert all(type(wall) is int and 0 <= wall < 128 for wall in layout)
        assert index % 2 == int(choice is None)
        if choice is not None:
            assert type(choice) is int and 0 <= choice <= TERMINAL_A
        key = index, stock, layout
        assert key not in rows
        rows[key] = (rank, choice)
    todo = [root]
    traversed = set()
    terminal_checks = 0
    child_edges = 0
    longest = {}
    next_by_key = {}
    for state in todo:
        key = key_of(state, old_walls)
        if key in traversed:
            continue
        traversed.add(key)
        rank, chosen = rows[key]
        exits = []
        for action, child in ACTIONS(state, identity):
            if action == MARK_B:
                assert state[2] == 0
                continue
            destination = TERMINAL_A if action == MARK_A else index_of(child)
            if chosen is not None and destination != chosen:
                continue
            child_edges += 1
            if child == MARK_A:
                terminal_checks += 1
                exits.append(None)
                continue
            child_key = key_of(child, old_walls)
            assert rows[child_key][0] < rank
            todo.append(child)
            exits.append(child_key)
        assert exits and (chosen is None or len(exits) == 1)
        next_by_key[key] = exits
    assert traversed == rows.keys()
    for key, _ in sorted(rows.items(), key=lambda item: item[1][0]):
        longest[key] = 1 + max(0 if child is None else longest[child] for child in next_by_key[key])
    return {"root_position": source["position"], "actual_stock": source["actualStock"],
            "certified_stock": [0, declared_stock], "rows": len(rows), "edges": child_edges,
            "goal_edges": terminal_checks, "worst_half_turns": longest[key_of(root, old_walls)]}


def main():
    assert not sys.flags.optimize
    parser = argparse.ArgumentParser()
    parser.add_argument("source", nargs="?", type=Path, default=HERE / "slice-c4-two-wall-certificate.json")
    args = parser.parse_args()
    rows = json.loads(args.source.read_text("utf-8-sig"))
    assert len(rows) == 1
    result = verify(rows[0])
    print(json.dumps(result, indent=2))
    check = args.source.with_name(args.source.stem + "-verification.json")
    check.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
