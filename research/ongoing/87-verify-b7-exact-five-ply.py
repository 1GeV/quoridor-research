"""Replay the positive and negative five-ply results at all b7 exceptions."""
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
GEOMETRY = run_path(str(HERE / "86-verify-b7-policy.py"))
REF = GEOMETRY["REF"]
ACTIONS = GEOMETRY["actions"]
REPLAY = GEOMETRY["replay"]
CELL = GEOMETRY["CELL"]
FINISH = GEOMETRY["finish_available"]
MOVABLE = REF["movable"]
CLOSED = REF["closed"]

EXPECTED_REPAIRS = {
    ("Vc7", "Vb7"): {"Va7"},
    ("Vc8", "Vb7"): {"Va7"},
    ("Vc7", "Vb8"): {"Va7"},
    ("Vc8", "Vb8"): {"Hc7", "Va7"},
}


def check_repair(after_wall):
    assert after_wall[:3] == (CELL("b7"), CELL("b4"), 1)
    first = ACTIONS(after_wall)
    second_count = 0
    for reply, child in first.items():
        assert isinstance(child, tuple), reply
        assert child[0] == CELL("b7") and 3 <= child[1][1] <= 5
        b8 = ACTIONS((child[0], child[1], 0, (0, 0), child[4])).get("b8")
        assert isinstance(b8, tuple), reply
        second = ACTIONS((*b8[:3], child[3], child[4]))
        assert second
        second_count += len(second)
        for last_reply, position in second.items():
            assert isinstance(position, tuple), (reply, last_reply)
            a, b, side, _, layout = position
            assert a == CELL("b8") and side == 0
            assert CELL("b9") in set(MOVABLE(a, b, CLOSED(layout))), (reply, last_reply)
    return {"first_B_replies": len(first), "second_B_replies": second_count}


def check_defense(pos, witness):
    after_reply = ACTIONS(pos)[witness["first_B_reply"]]
    assert isinstance(after_reply, tuple)
    a, b, side, stocks, layout = after_reply
    assert side == 0 and 6 <= a[1] <= 8 and 3 <= b[1] <= 5
    assert not FINISH(after_reply)
    # An A wall cannot improve its current finish. Without a listed B wall,
    # B moves its pawn (by up to two rows) and stays below row 8. The final
    # A action can reach row 9 only by a regular step.
    expected = set()
    second_walls = witness["second_B_walls"]
    for step, child in ACTIONS((a, b, side, (0, 0), layout)).items():
        assert isinstance(child, tuple)
        if CELL("b9")[1] not in {dest[1] for dest in MOVABLE(child[0], b, CLOSED(layout))}:
            continue
        expected.add(step)
        response = ACTIONS((*child[:3], stocks, layout))[second_walls[step]]
        assert isinstance(response, tuple) and not FINISH(response)
    assert expected == set(second_walls)


def main():
    assert not sys.flags.optimize
    certificates = json.loads((HERE / "87-b7-five-ply-defense.json").read_text(encoding="utf-8-sig"))
    result = []
    seen = set()
    for instance in certificates:
        history = instance["history"]
        key = history[33], history[-1]
        assert key not in seen
        seen.add(key)
        position = REPLAY(history)
        assert position[:4] == (CELL("b7"), CELL("b4"), 0, (4, 4))
        first_actions = ACTIONS(position)
        assert all(isinstance(z, tuple) for z in first_actions.values())
        assert len(first_actions) == instance["A_actions"]
        repairs = set(instance["unproved"])
        assert repairs == EXPECTED_REPAIRS.get(key, set())
        assert set(instance["covered"]) == set(first_actions) - repairs
        checks = {}
        for choice, in_game in first_actions.items():
            if choice in repairs:
                assert choice[0] in "HV"
                checks[choice] = check_repair(in_game)
            else:
                check_defense(in_game, instance["covered"][choice])
        result.append({"initial_branch": key[0], "B_b7_reply": key[1],
                       "A_actions": len(first_actions), "checked_defenses": len(instance["covered"]),
                       "winning_repairs": checks, "five_ply_outcome": "A-wins" if checks else "A-delayed"})
    assert seen == {(branch, reply) for branch in ("Vc7", "Vc8") for reply in GEOMETRY["EXCEPTIONS"]}
    (HERE / "87-b7-exact-five-ply-replay.json").write_text(
        json.dumps(result, indent=2) + "\n", encoding="utf-8")
    for row in result:
        print(row)


if __name__ == "__main__":
    main()
