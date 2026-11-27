"""Independently check the route legality of the preferred early guard."""
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
R = run_path(str(HERE / "frontier-verify.py"))


def main():
    assert not sys.flags.optimize
    slots, compatible = R["SLOTS"], R["compatible"]
    stop = ("H", 4, 2)
    guard = ("H", 4, 8)
    board_cases = 0
    for earlier in ((), (stop,)):
        for initial in (None, *slots):
            if initial and not compatible(initial, earlier):
                continue
            board = (*earlier, initial) if initial else earlier
            if not compatible(guard, board):
                continue
            after = (*board, guard)
            for rank in (1, 9):
                assert R["goal_component"](board, rank) <= R["goal_component"](after, rank)
            board_cases += 1
    assert board_cases == 246
    print(json.dumps({"coordinate_boards": board_cases, "goal_components": 2 * board_cases}))


if __name__ == "__main__":
    main()
