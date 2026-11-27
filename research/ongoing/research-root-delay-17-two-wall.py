"""Search for a two-placement defense on the verified 17-turn witness."""

from functools import lru_cache
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
RULES = run_path(str(HERE / "research-root-delay-16-seven-counterexample.py"))
legal, name, bfs = (RULES[key] for key in ("legal", "name", "BFS"))
HORIZON = 17


@lru_cache(maxsize=4096)
def distance(pawn, layout):
    labels = (orientation + name((file, row)) for orientation, file, row in layout)
    file, row = pawn
    return bfs["distance"]((file - 1, row), 9, bfs["blocked"](labels))


def distance_reply(state, turn, counters):
    pawn, _, side, _, layout = state
    assert side == 1
    before = distance(pawn, layout)
    assert before is not None
    if turn + before > HORIZON:
        return "shuttle"
    for action, child in legal(state).items():
        if action.startswith(("H", "V")):
            counters["second_placements"] += 1
            after = distance(pawn, child[4])
            assert after is not None
            if turn + after > HORIZON:
                return action
    return None


def prepare(state, turn, counters):
    pawn, _, side, reserves, _ = state
    assert side == 1 and reserves[1] >= 2
    for action, child in legal(state).items():
        if not action.startswith(("H", "V")):
            continue
        counters["first_placements"] += 1
        replies = legal(child)
        if "A-wins" in replies:
            continue
        bound = distance(pawn, child[4])
        assert bound is not None
        choices = {}
        # Test pawn replies first. If spending a turn alone pushes the clock
        # past the distance, every attacker wall is safe without a new search.
        for reply, reply_state in sorted(replies.items(), key=lambda item: len(item[0])):
            counters["replies"] += 1
            if reply.startswith(("H", "V")) and turn + 1 + bound > HORIZON:
                choices[reply] = "shuttle"
                continue
            choice = distance_reply(reply_state, turn + 1, counters)
            if choice is None:
                break
            choices[reply] = choice
        if choices.keys() == replies.keys():
            return {"turn": turn, "pawns": list(map(name, state[:2])),
                    "wall": action, "by_attacker_reply": choices}
    return None


def main():
    assert not sys.flags.optimize
    source = HERE / "research-root-delay-17-eight-incidences-8-suffix-global-stop-audit-distance-repair-any-horizontal.json"
    witness, = json.loads(source.read_text("utf-8"))["witnesses"]
    checked = RULES["verify"](witness, 8, HORIZON)
    assert checked["earliest_distance_exit"] is None
    state = (5, 1), (5, 9), 0, (10, 10), ()
    assert witness["attackerFirst"]
    counters = {"first_placements": 0, "second_placements": 0, "replies": 0}
    result = None
    for turn, (attack, defense) in enumerate(zip(witness["history"][::2], witness["history"][1::2]), 1):
        state = legal(state)[attack]
        if ("H", 4, 8) in state[4]:
            result = prepare(state, turn, counters)
            if result:
                break
        state = legal(state)[defense]
    report = {"witness": witness, "settled_prefix": result, "search": counters}
    destination = HERE / "research-root-delay-17-two-wall-check.json"
    destination.write_text(json.dumps(report, indent=2) + "\n", "utf-8")
    print(json.dumps({"turn": result["turn"] if result else None, "wall": result["wall"] if result else None,
                      "covered_replies": len(result["by_attacker_reply"]) if result else 0, **counters}))


if __name__ == "__main__":
    main()
