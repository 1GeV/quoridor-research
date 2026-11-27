"""Check the concrete cut witnesses for the Lean unique-exit theorem."""
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
GUARDS = run_path(str(HERE / "frontier-vb7-c6-guarded-routes.py"))
LEGAL, CELL, NAME, ADJ, EDGE, CLOSED = (GUARDS[name] for name in
                                       ("LEGAL", "CELL", "NAME", "ADJ", "EDGE", "CLOSED"))


def replay(actions):
    state = CELL("e1"), CELL("e9"), 0, (10, 10), ()
    for action in actions:
        state = LEGAL(state)[action]
    return state


def check(layout, region, departure, arrival, goal_row):
    assert all(cell[1] != goal_row for cell in region)
    blocked = CLOSED(layout)
    exits = {(cell, other) for cell in region for other in ADJ[cell]
             if other not in region and EDGE(cell, other) not in blocked}
    assert exits == {(departure, arrival)}, (region, exits)
    return {"region": sorted(map(NAME, region)), "exit": [NAME(departure), NAME(arrival)],
            "goal_row": goal_row}


def main():
    assert not sys.flags.optimize
    prefix = json.loads((HERE / "frontier-vb7-c8-funnel.json").read_text("utf-8-sig"))["history"]
    spine = prefix + ["g4", "c7", "f4", "c6", "Vb5", "Vc5"]
    upper = replay(prefix)
    lower = replay(spine)
    cases = []
    for board, region, u, v in (
        (upper, ["c8"], "c8", "c7"),
        (upper, ["c8", "c7"], "c7", "c6"),
        (lower, ["c8", "c7", "c6"], "c6", "c5"),
        (lower, ["c8", "c7", "c6", "c5"], "c5", "c4"),
    ):
        cells = set(map(CELL, region))
        assert board[0] in cells
        cases.append(check(board[4], cells, CELL(u), CELL(v), 9))
    for board in (upper, lower):
        cases.append(check(board[4], {cell for cell in ADJ if cell[1] < 9},
                           CELL("a8"), CELL("a9"), 9))
        cases.append(check(board[4], {cell for cell in ADJ if cell[1] > 2},
                           CELL("a3"), CELL("a2"), 1))
    result = {"upper_history": prefix, "lower_history": spine, "checked_cuts": cases}
    (HERE / "frontier-vb7-cut-witnesses.json").write_text(json.dumps(result, indent=2) + "\n",
                                                        encoding="utf-8")
    print("Checked", len(cases), "cut witnesses.")


if __name__ == "__main__":
    main()
