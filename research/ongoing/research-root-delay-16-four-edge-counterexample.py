"""Replay the sixteen-turn edge attack using the coordinate game rules."""
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
RULES = run_path(str(HERE / "frontier-verify.py"))
ACTIONS, CELL = (RULES[key] for key in ("actions", "parse_cell"))
GUARDS = ("Hd8", "He8")


def legal(state):
    return dict(ACTIONS(state, lambda *parts: parts))


def name(cell):
    return chr(96 + cell[0]) + str(cell[1])


def mirror(action):
    if action[0] in "HV":
        return action[0] + chr(ord("a") + ord("h") - ord(action[1])) + action[2]
    return chr(ord("a") + ord("i") - ord(action[0])) + action[1]


def defense(state, previous, high, guard, extra, turn):
    attack, defend, side, _, layout = state
    assert side == 1
    column, rank = attack
    options = legal(state)
    if guard is None and turn == 1 and attack == CELL("e2") and not layout:
        assert "Hd2" in options
        return "Hd2", 2, guard, extra
    new_rank = rank > high
    flexible_stop = extra > 0 and rank == high and attack != previous
    if guard and 2 <= rank <= 8 and (new_rank or flexible_stop):
        for anchor in (column - 1, column):
            wall = "H" + name((anchor, rank))
            if 1 <= anchor <= 8 and wall in options:
                return wall, rank, guard, extra - int(not new_rank)
    high = max(high, rank)
    if guard is None:
        existing = {orientation + name((x, y)) for orientation, x, y in layout}
        for wall in GUARDS:
            if wall in existing:
                guard = wall
                break
            if wall in options:
                return wall, high, wall, extra
        assert guard is not None
    left_file = ord(guard[1]) - 96
    assert defend[1] == 9 and defend[0] in (left_file, left_file + 1)
    target = name((2 * left_file + 1 - defend[0], 9))
    assert target in options
    return target, high, guard, extra


def replay(attack, attacker_first):
    state = ((5, 1), (5, 9), 0 if attacker_first else 1, (10, 10), ())
    high, guard, extra = 1, None, 2
    opening, actions = [], []
    if not attacker_first:
        move, high, guard, extra = defense(state, state[0], high, guard, extra, 0)
        state = legal(state)[move]
        opening.append(move)
    for turn, move in enumerate(attack, 1):
        prior = state[0]
        options = legal(state)
        if move == "A-wins":
            assert turn == len(attack) == 16
            assert state[:4] == (prior, state[1], 0, (6, 9)) and prior[1] == 8
            assert options[move] == move and guard in GUARDS and extra == 2
            return {"attacker_first": attacker_first, "attack": attack, "defense": actions,
                    "opening_defense": opening, "final_live_square": name(prior), "attacker_turns": turn}
        state = options[move]
        reply, high, guard, extra = defense(state, prior, high, guard, extra, turn)
        state = legal(state)[reply]
        actions.append(reply)
    raise AssertionError("The run must end with a goal move.")


def main():
    assert not sys.flags.optimize
    path = HERE / "research-root-delay-16-four-1-24-timed.json"
    witness = json.loads(path.read_text())["witness"]
    assert witness["attackerFirst"]
    attack = witness["reply"][::2]
    assert [action for action in attack if action[0] == "V"] == ["Va1", "Va3", "Va5", "Va7"]
    right = [mirror(action) if action != "A-wins" else action for action in attack]
    results = [replay(moves, first) for moves in (attack, right) for first in (True, False)]
    assert results[0]["defense"] == witness["reply"][1::2]
    output = json.dumps({"witnesses": results}, indent=2) + "\n"
    (HERE / "research-root-delay-16-four-edge-counterexample-check.json").write_text(output)
    print(json.dumps({"independent_replays": len(results), "attacker_turns": 16}))


if __name__ == "__main__":
    main()
