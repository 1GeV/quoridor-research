"""Generate independent scalar answers for the last-wall bitset prototype."""
from functools import lru_cache
from pathlib import Path
from random import Random
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
F = run_path(str(HERE / "frontier-verify.py"))
actions, parse_cell, parse_wall = F["actions"], F["parse_cell"], F["parse_wall"]
closed, movable, goal_component, wall_layouts = (F[k] for k in (
    "closed", "movable", "goal_component", "wall_layouts"))
TERMINALS = F["TERMINALS"]
literal = lambda *args: args
square = lambda p: chr(96 + p[0]) + str(p[1])
slot_name = lambda w: w[0] + square(w[1:])
is_goal = lambda p, side: p[1] == (9, 1)[side]


def make_scalar(attacker):
    @lru_cache(maxsize=20000)
    def wins(a, b, turn, layout, last, ply):
        if not ply:
            return False
        pawns = a, b
        owned = turn == attacker
        children = []
        for dest in movable(pawns[turn], pawns[1 - turn], closed(layout)):
            if is_goal(dest, turn):
                children.append(owned)
            else:
                na, nb = (a, dest) if turn else (dest, b)
                children.append(wins(na, nb, 1 - turn, layout, last, ply - 1))
            if children[-1] == owned:
                return owned
        if last and not owned:
            for _, after in legal_layouts(layout, a, b):
                if not wins(a, b, attacker, after, False, ply - 1):
                    return False
                children.append(True)
        return bool(children) and not owned

    return wins


def legal_layouts(layout, a, b):
    for slot, after in wall_layouts(layout):
        if a in goal_component(after, 9) and b in goal_component(after, 1):
            yield slot, after


def from_prefix(initial, history):
    state = (5, 1), (5, 9), 0, tuple(initial), ()
    for label in history:
        state = dict(actions(state, literal))[label]
        assert isinstance(state, tuple)
    return state


def main():
    if sys.flags.optimize:
        raise RuntimeError("Run reference generation without Python optimization.")
    rng = Random(261126)
    named = json.loads((HERE / "frontier-cases.json").read_text())
    fixture = json.loads((HERE / "frontier-route-certificate.json").read_text())["results"][0]
    states = [(case["name"], from_prefix(case.get("initial", (10, 10)), case["history"]))
              for case in [*named, fixture] if case["name"] != "Stage 45 e7/e2 mirrored cut"]
    # In the second fixture the new wall Ve7 enables the diagonal A win
    # d8 -> e9 through e8. The first fixture is its vertical/colour reflection.
    states.extend([
        ("Wall-enabled A goal", (parse_cell("d8"), parse_cell("e8"), 0, (1, 1), (parse_wall("Hc8"),))),
        ("Wall-enabled B goal", (parse_cell("e2"), parse_cell("d2"), 1, (1, 1), (parse_wall("Hc1"),))),
    ])
    # Sample both sparse and dense reachable boards without using engine replays.
    for j in range(25):
        state = (5, 1), (5, 9), 0, (10, 10), ()
        for _ in range(4 + j):
            legal = [(act, next_) for act, next_ in actions(state, literal) if isinstance(next_, tuple)]
            walls = [(act, next_) for act, next_ in legal if act[0] in "HV"]
            pawns = [(act, next_) for act, next_ in legal if act[0] not in "HV"]
            _, state = rng.choice((walls if rng.random() < 0.67 else pawns) or legal)
        states.append((f"Seeded legal prefix {j + 1}", state))

    # Include horizon 8/10 for selected realistic endgames; the generator
    # uses separate caches for each attacker and starting layout.
    rows = []
    for i, (name, (a, b, turn, _, layout)) in enumerate(states):
        legal = list(legal_layouts(layout, a, b))
        cut = len(wall_layouts(layout)) - len(legal)
        for attacker in (0, 1):
            scalar = make_scalar(attacker)
            horizons = range(0, 8) if i < 9 else (1, 2, 4, 6)
            queries = []
            for ply in horizons:
                # Test both who moves now and an exact list of winning,
                # legal layouts at this pawn pair after a wall has been played.
                for mover in (turn, 1 - turn):
                    result = scalar(a, b, mover, layout, True, ply)
                    success = sorted(slot_name(w) for w, after in legal
                                     if scalar(a, b, mover, after, False, ply))
                    queries.append({"turn": mover, "ply": ply, "force": result, "wins": success})
            rows.append({"name": name, "pawn": list(map(square, (a, b))), "attacker": attacker,
                         "placed": list(map(slot_name, layout)), "legal": sorted(slot_name(s) for s, _ in legal),
                         "routeIllegal": cut, "queries": queries})
    print(json.dumps(rows, separators=(",", ":")))


if __name__ == "__main__":
    main()
