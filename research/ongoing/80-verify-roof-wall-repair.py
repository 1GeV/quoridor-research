"""Replay the d8 frontier and check a wall repair of the c8 race."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
F = run_path(str(HERE / "frontier-verify.py"))
R = F["rules"]
actions = F["actions"]
cell = F["parse_cell"]
edge = R["edge"]
closed = F["closed"]
distances = R["distances"]
movable = R["movable"]
adjacent = R["NEIGHBORS"]
identity = lambda *args: args
suffix = tuple(map(cell, ("c8", "b8", "a8", "a9")))


def protects_suffix(state):
    """Check the whole suffix in a reference graph before future wall play."""
    a, b, turn, _, layout = state
    if a != suffix[0]:
        return False
    blocked = closed(layout)
    b_distances = distances(b, blocked)
    extra_b_turn = int(turn == 1)
    b_turns_before_finish = len(suffix) - 2 + extra_b_turn
    if any(b_distances.get(goal, 82) <= b_turns_before_finish
           for goal in adjacent if goal[1] == 1):
        return False
    for index, (start, target) in enumerate(zip(suffix, suffix[1:])):
        wall_edge = edge(start, target)
        if target not in adjacent[start] or wall_edge in blocked:
            return False
        # B cannot occupy the next landing, or contact A before a B
        # turn while A waits at this start. Thus B never gets a jump.
        possible_b_steps = index + extra_b_turn
        if b_distances.get(start, 82) <= possible_b_steps + 1:
            return False
        if b_distances.get(target, 82) <= possible_b_steps:
            return False
        cut_component = distances(start, blocked | {wall_edge})
        if any(point[1] == 9 for point in cut_component):
            return False
    return True


def continuation(state):
    a, b, turn, stock, layout = state
    assert turn == 0
    if cell("c8") not in movable(a, b, closed(layout)):
        return None
    after_step = cell("c8"), b, 1, stock, layout
    bound = 3
    cut_branches = {}
    replies = dict(actions(after_step, identity))
    if not replies:
        return None
    for reply, response in replies.items():
        if isinstance(response, str):
            return None
        runner, opponent, _, _, walls = response
        if any(target[1] == 9 for target in movable(runner, opponent, closed(walls))):
            continue
        if reply != "Hb8":
            return None
        if protects_suffix(response):
            cut_branches[reply] = "follow suffix"
            bound = max(bound, 7)
        else:
            repair = dict(actions(response, identity)).get("Ha7")
            if not repair or not protects_suffix(repair):
                return None
            cut_branches[reply] = "place Ha7, then follow suffix"
            bound = max(bound, 9)
    return {"bound": bound, "immediateReplies": len(replies), "cuts": cut_branches}


def main():
    fixtures = run_path(str(HERE / "frontier-roof-predecessor-cases.py"))
    parent = fixtures["state"]
    replies = dict(actions(parent, identity))
    assert parent[:4] == ((4, 8), (8, 4), 1, (5, 7))
    assert len(replies) == 106
    found, unresolved = {}, []
    for reply, state in replies.items():
        assert not isinstance(state, str)
        witness = continuation(state)
        if witness is None:
            unresolved.append(reply)
        else:
            found[reply] = witness
    assert all(found[move]["bound"] == 9 for move in ("g4", "i4", "h3", "h5"))
    assert found["Ha7"]["bound"] == 7
    assert all(found[move]["bound"] == 3 for move in ("Ha8", "Vb8"))
    assert "Hb8" in unresolved
    report = {
        "totalReplies": len(replies),
        "certified": len(found),
        "byBound": dict(sorted(Counter(w["bound"] for w in found.values()).items())),
        "unresolved": unresolved,
        "witnesses": found,
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    assert not sys.flags.optimize
    main()
