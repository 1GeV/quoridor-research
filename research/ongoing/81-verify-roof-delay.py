"""Check compact B defenses against short wins from five roof entries."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
F = run_path(str(HERE / "frontier-verify.py"))
R = F["rules"]
actions, parse_wall = F["actions"], F["parse_wall"]
component, wall_index = F["goal_component"], F["wall_index"]
identity = lambda *args: args


def wall_reply(child, label):
    a, b, turn, stocks, layout = child
    assert turn == 1
    wall = parse_wall(label)
    if not stocks[1] or not R["compatible"](wall, layout):
        return None
    updated = tuple(sorted((*layout, wall), key=wall_index))
    if a not in component(updated, 9) or b not in component(updated, 1):
        return None
    return a, b, 0, (stocks[0], stocks[1] - 1), updated


def too_far(state, time):
    a, b, turn, _, layout = state
    assert turn == 0 and time > 0 and time % 2 == 1
    # The first gap-1 half-turns cannot contain a jump. Before a
    # first jump, each prior half-turn reduces Manhattan distance by <= 1.
    gap = abs(a[0] - b[0]) + abs(a[1] - b[1])
    regular = (min(time, gap - 1) + 1) // 2
    covered = 2 * ((time + 1) // 2) - regular
    d = R["distances"](a, F["closed"](layout))
    return all(d.get(p, 82) > covered for p in R["NEIGHBORS"] if p[1] == 9)


def cover(state, time, candidates, continuation=None):
    seen = Counter()
    for move, child in actions(state, identity):
        assert not isinstance(child, str), "A wins immediately"
        if continuation and move == continuation[0]:
            next_state = wall_reply(child, continuation[1])
            assert next_state is not None
            seen[continuation[1] + " (continue)"] += 1
            continue
        for label in candidates:
            after = wall_reply(child, label)
            if after is not None and too_far(after, time - 2):
                seen[label] += 1
                break
        else:
            raise AssertionError((move, time, candidates))
    assert seen
    if continuation is None:
        return dict(seen)
    assert seen[continuation[1] + " (continue)"] == 1
    first, reply, next_candidates = continuation
    next_state = wall_reply(dict(actions(state, identity))[first], reply)
    return {"firstRound": dict(seen), "continued": cover(next_state, time - 2, next_candidates)}


def main():
    fixture = run_path(str(HERE / "frontier-roof-predecessor-cases.py"))
    replies = dict(actions(fixture["state"], identity))
    result = {}
    for label in ("g4", "i4", "h3", "h5"):
        result[label] = {
            "noAWinThrough": 7,
            "certifiedAlternatives": cover(
                replies[label], 7, ("Vc7", "Hb8"),
                ("c8", "Hb8", ("Vb7", "Va7", "Vc7")),
            ),
        }
    result["Hb8"] = {
        "noAWinThrough": 11,
        "certifiedAlternatives": cover(
            replies["Hb8"], 11, ("Vc7", "Vb7"),
            ("d7", "Vc7", ("Vb7", "Va7", "Va8", "Hd6")),
        ),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    assert not sys.flags.optimize
    main()
