"""Check full-rule continuations after selected observations following c5."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
PRIOR = run_path(str(HERE / "156-verify-seam-full-coverage.py"))
SEAM = PRIOR["PRIOR"]
GRAPH, RULES, CELL, NAME, REPLAY, load, PROBE = (
    SEAM[key] for key in ("GRAPH", "RULES", "CELL", "NAME", "REPLAY", "load", "PROBE")
)
ACTIONS = PRIOR["STAGE100"]["ACTIONS"]
OUTPUT = HERE / "157-d5-pawn-reply-continuations-check.json"
START = CELL("c5")
DEFENDERS = frozenset(map(CELL, ("f3", "f5", "g4")))
A_REPLIES = {"pawn": "b5", "Ha7": "c6", "Hb7": "b5", "Hb8": "b5",
             "Hd5": "Vb8", "Vb6": "Ha8"}
REPAIRS = {("pawn", "Ha7"): "Vb8"}
ROUTE_TEST_CAP = 4000
DISCOVERY_CALLS = Counter()


def observations(pivot, board, defenders):
    closed = RULES["closed"](board)
    for reply, new_board, possible in PROBE["replies"](pivot, board, defenders):
        if reply == "pawn":
            possible = {target for b in defenders for target in RULES["movable"](b, pivot, closed)}
        assert possible and all(b[1] > 1 for b in possible)
        yield reply, new_board, possible


def play(pivot, board, defenders, move):
    if move[0] in "HV":
        new_board = PROBE["wall"](pivot, board, defenders, move)
        assert new_board is not None
        return pivot, new_board
    target = CELL(move)
    assert target in GRAPH["neighbors"](pivot, RULES["closed"](board)) and target not in defenders
    return target, board


def verify_route(pivot, board, defenders, plan):
    wall, route = plan
    path = GRAPH["path_cells"](route)
    assert path[0] == pivot
    if wall:
        board = PROBE["wall"](pivot, board, defenders, wall)
        assert board is not None
        GRAPH["check_cuts"](board, GRAPH["path_edges"](path), pivot, defenders)
        defenders = GRAPH["project"](defenders, pivot, RULES["closed"](board))
    GRAPH["verify_finish"](board, path, defenders, b_has_walls=True)
    return 2 * len(path) - 3 + 2 * bool(wall)


def find_leaf(pivot, board, defenders):
    DISCOVERY_CALLS["finish"] += 1
    assert DISCOVERY_CALLS.total() <= ROUTE_TEST_CAP
    plan = PROBE["finish"](pivot, board, frozenset(defenders), 9)
    if plan is not None:
        return {"plan": list(plan)}
    options = {}
    for b in sorted(defenders):
        DISCOVERY_CALLS["finish"] += 1
        assert DISCOVERY_CALLS.total() <= ROUTE_TEST_CAP
        option = PROBE["finish"](pivot, board, frozenset({b}), 9)
        assert option is not None, (NAME(pivot), NAME(b), board)
        options[NAME(b)] = list(option)
    return {"by_B_square": options}


def check_leaf(pivot, board, defenders, leaf):
    if "plan" in leaf:
        return verify_route(pivot, board, defenders, leaf["plan"])
    plans = leaf["by_B_square"]
    assert plans.keys() == {NAME(b) for b in defenders}
    return max(verify_route(pivot, board, {b}, plans[NAME(b)]) for b in defenders)


def check_exchange(first, pivot, board, defenders, generate, saved, counts):
    move = A_REPLIES[first]
    pivot, board = play(pivot, board, defenders, move)
    policy = {}
    bounds = []
    for reply, child, possible in observations(pivot, board, defenders):
        counts["second"] += 1
        saved_node = None if generate else saved[reply]
        repair = REPAIRS.get((first, reply))
        if repair:
            dest, repaired = play(pivot, child, possible, repair)
            plans = {}
            possible_bounds = []
            for response, trial, final in observations(dest, repaired, possible):
                counts["third"] += 1
                plan = find_leaf(dest, trial, final) if generate else saved_node[response]
                possible_bounds.append(check_leaf(dest, trial, final, plan))
                plans[response] = plan
            if not generate:
                assert plans.keys() == saved_node.keys()
            policy[reply] = plans
            bounds.append(2 + max(possible_bounds))
        else:
            plan = find_leaf(pivot, child, possible) if generate else saved_node
            policy[reply] = plan
            bounds.append(check_leaf(pivot, child, possible, plan))
    if not generate:
        assert policy.keys() == saved.keys()
    return policy, 2 + max(bounds)


def main():
    assert sys.flags.optimize == 0
    approach = load("100-d5-seam-transfer-check.json")
    history = approach["history_before_A_repair"][:-1]
    root = REPLAY(history)
    assert len(history) == 41 and root[:4] == (CELL("d5"), CELL("f4"), 1, (4, 5))
    exact_histories = {}
    for square in DEFENDERS:
        line = history + [NAME(square), "c5"]
        replayed = REPLAY(line)
        assert replayed == (START, square, 1, (4, 5), root[4])
        exact_histories[NAME(square)] = line
    group = {name: (board, ds) for name, board, ds in observations(START, root[4], DEFENDERS)}
    assert len(group) == 92
    generate = sys.argv[1:] == ["--generate"]
    if generate:
        saved = {}
    else:
        assert not sys.argv[1:]
        saved = load(OUTPUT.name)
    policies, deadlines = {}, {}
    counts = Counter()
    for reply in A_REPLIES:
        board, defenders = group[reply]
        policies[reply], bound = check_exchange(reply, START, board, defenders, generate,
                                               None if generate else saved["policies"][reply], counts)
        deadlines[reply] = 44 + bound
    result = {"histories": exact_histories, "first_observations": len(group), "A_replies": A_REPLIES,
              "covered": sorted(A_REPLIES), "policies": policies, "deadlines": deadlines,
              "counts": dict(counts)}
    if generate:
        OUTPUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert saved == result
    print("Verified", len(policies), "of", len(group), "observations after c5.")
    print("Deadlines", deadlines, "Reply counts", dict(counts))


if __name__ == "__main__":
    main()
