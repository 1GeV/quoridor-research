"""Independently replay the ranked last-wall certificates for three near cuts."""
from collections import Counter, deque
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
FAMILY = run_path(str(HERE / "254-verify-vd4-hb7-repair-envelope.py"))
ACTIONS, CELL, REPLAY, load = (FAMILY[key] for key in ("ACTIONS", "CELL", "REPLAY", "load"))
OUT = HERE / "255-vd4-hb7-near-policy-check.json"


def encode(a, b, side):
    ax, ay = a
    bx, by = b
    return 162 * ((ay - 1) * 9 + ax - 1) + 2 * ((by - 1) * 9 + bx - 1) + side


def verify(source, cut="Hb7"):
    previous = load("254-vd4-hb7-repair-envelope-check.json")
    count, frontier = FAMILY["fixtures"](previous["prefix"], cut)
    assert count == previous["arrivals_after_56"]
    if cut == "Hb7":
        assert set(source["roots"]) == set(previous["open"]) == {"b3", "c4", "d3"}
    else:
        assert cut == "Hc7" and set(source["roots"]) == set(frontier) == set(previous["legal_cut_B_squares"])
    live = {(pos, rank): action for pos, rank, action in source["live"]}
    spent = {wall: {pos: (rank, action) for pos, rank, action in rows}
             for wall, rows in source["spent"].items()}
    assert len(live) == len(source["live"])
    assert all(len(rows) == len(source["spent"][wall]) for wall, rows in spent.items())

    positions = deque()
    histories = {}
    for name, (pos, rank) in sorted(source["roots"].items()):
        start, prefix = frontier[name]
        complete = prefix + ["Vb3"]
        actual = ACTIONS(start)["Vb3"]
        assert len(complete) == 59 and actual == REPLAY(complete)
        assert actual[:4] == (CELL("c7"), CELL(name), 1, (2, 1))
        assert pos == encode(*actual[:3]) and rank == 24
        positions.append((None, actual, rank))
        histories[name] = complete

    counts = Counter()
    seen_live, seen_spent = set(), set()
    while positions:
        wall, state, ceiling = positions.popleft()
        pos = encode(*state[:3])
        a, b, side, stock, board = state
        assert stock == (2, int(wall is None))
        if wall is None:
            rank, choice = ceiling, live[pos, ceiling]
            if (pos, rank) in seen_live:
                continue
            seen_live.add((pos, rank))
        else:
            rank, choice = spent[wall][pos]
            assert rank <= ceiling
            if (wall, pos) in seen_spent:
                continue
            seen_spent.add((wall, pos))
        assert isinstance(rank, int) and rank > 0
        # The rows choose only pawn moves for A. Removing its unused
        # stock on A turns leaves all those move rules unchanged.
        actions = ACTIONS(state if side else (a, b, side, (0, stock[1]), board))
        if side == 0:
            assert choice is not None and choice in actions and choice[0] not in "HV"
            actions = {choice: actions[choice]}
        else:
            assert choice is None and actions
        for label, child in actions.items():
            counts["checked_transitions"] += 1
            if isinstance(child, str):
                assert child == "A-wins" and side == 0
                continue
            child = child[0], child[1], child[2], (2, child[3][1]), child[4]
            if label[0] in "HV":
                assert wall is None and side == 1 and child[3][1] == 0
                counts["checked_last_wall_replies"] += 1
                next_wall = label
            else:
                next_wall = wall
            positions.append((next_wall, child, rank - 1))
    assert seen_live == live.keys()
    assert seen_spent == {(wall, pos) for wall, rows in spent.items() for pos in rows}
    return {"histories": histories, "A_win_by": 83, "live_rows": len(seen_live),
            "spent_rows": len(seen_spent), "spent_layouts": len(spent),
            "checks": dict(counts)}


def main():
    assert not sys.flags.optimize
    record = sys.argv[1:] == ["--record"]
    assert record or not sys.argv[1:]
    report = verify(load("255-vd4-hb7-near-policy.json"))
    if record:
        OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    else:
        assert report == load(OUT.name)
    print({key: value for key, value in report.items() if key != "histories"})


if __name__ == "__main__":
    main()
