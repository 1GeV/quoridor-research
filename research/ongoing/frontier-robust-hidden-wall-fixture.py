"""Construct a legal prefix for a one-defender-wall stress test."""
from collections import deque
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
RULES = run_path(str(HERE / "frontier-verify.py"))
actions = RULES["actions"]
cell = RULES["parse_cell"]


def identity(*state):
    return state


def construct_case(standard=False):
    initial = (10, 10 if standard else 5)
    setup = ("Hc6", "Hf6", "Hc7", "Hf7", "Hc8", "Hf8", "Hb1", "Hf1")
    if standard:
        setup += ("d1", "Vh4", "e1", "Hh3", "d1", "Vh7", "e1", "Ha7", "d1", "Ha8")
    state = (cell("e1"), cell("e9"), 0, initial, ())
    for placement in setup:
        state = dict(actions(state, identity))[placement]

    goal = (cell("e6"), cell("d3"), 1)
    # Infinite revisiting is irrelevant for prefix reachability.
    todo = deque([(state, ())])
    reached = {state}
    while todo:
        current, history = todo.popleft()
        if current[:3] == goal:
            label = "Standard-reachable" if standard else "Custom-stock"
            return {"name": f"{label} protected e-file race with live defender wall",
                    "initial": initial, "history": setup + history,
                    "position": ["e6", "d3", "B"], "reserves": current[3]}
        pawn_only = (*current[:3], (0, 0), current[4])
        for move, child in actions(pawn_only, identity):
            if isinstance(child, str):
                continue
            restored = (*child[:3], current[3], child[4])
            if restored not in reached:
                reached.add(restored)
                todo.append((restored, history + (move,)))
    raise RuntimeError("No legal prefix reaches the stress test")


if __name__ == "__main__":
    Path(sys.argv[1]).write_text(json.dumps([construct_case("--standard" in sys.argv[2:])], indent=2) + "\n",
                                 encoding="utf-8")
