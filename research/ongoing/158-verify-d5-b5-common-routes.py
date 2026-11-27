"""Check most unchanged b5 starts after the d5 pawn alternatives."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
PRIOR = run_path(str(HERE / "157-verify-d5-pawn-reply-continuations.py"))
B5_MENU = run_path(str(HERE / "147-verify-seam-b5-route-menu.py"))
TRANSFER = run_path(str(HERE / "107-verify-seam-one-wall-transfer.py"))
GRAPH, RULES, CELL, NAME, REPLAY, load = (
    PRIOR[key] for key in ("GRAPH", "RULES", "CELL", "NAME", "REPLAY", "load")
)
B5 = CELL("b5")
B5_CORE = TRANSFER["BASE"]
OBSERVATIONS = PRIOR["observations"]
OUTPUT = HERE / "158-d5-b5-common-routes-check.json"
TEMPLATES = tuple(dict.fromkeys((*TRANSFER["TEMPLATES"], *B5_MENU["PLANS"])))
SKIP = {"Vb4", "Vb5"}


@lru_cache(maxsize=15000)
def find_route(board, defenders, preferred):
    for plan in dict.fromkeys((*preferred, *TEMPLATES)):
        try:
            PRIOR["verify_route"](B5, board, defenders, plan)
        except AssertionError:
            continue
        return plan
    return None


def choose_leaf(board, defenders, first, second):
    early = B5_CORE["FIRST"].get(first, B5_CORE["FIRST_DEFAULT"])
    late = B5_CORE["FIRST"].get(second, B5_CORE["FIRST_DEFAULT"])
    preferred = (late, early) if second != "pawn" else (early,)
    if plan := find_route(board, frozenset(defenders), preferred):
        return {"plan": list(plan)}
    choices = {}
    for b in sorted(defenders):
        if plan := find_route(board, frozenset({b}), preferred):
            choices[NAME(b)] = list(plan)
        else:
            return None
    return {"by_B_square": choices}


def attempt_repair(board, defenders):
    try:
        pivot, repaired = PRIOR["play"](B5, board, defenders, "Vb8")
    except AssertionError:
        return None
    assert pivot == B5
    choices = {}
    for label, trial, near in OBSERVATIONS(B5, repaired, defenders):
        result = choose_leaf(trial, near, "Vb8", label)
        if result is None:
            return None
        choices[label] = result
    return {"repair": "Vb8", "children": choices}


def build(first, board, defenders):
    pivot, board = PRIOR["play"](CELL("c5"), board, defenders, "b5")
    assert pivot == B5
    plans = {}
    for label, trial, near in OBSERVATIONS(B5, board, defenders):
        plan = choose_leaf(trial, near, first, label)
        if plan is None and label == "Ha7":
            plan = attempt_repair(trial, near)
        if plan is None:
            return None, label
        plans[label] = plan
    return plans, None


def check(first, board, defenders, policy, counts):
    pivot, board = PRIOR["play"](CELL("c5"), board, defenders, "b5")
    assert pivot == B5
    replies = {name: (trial, ds) for name, trial, ds in OBSERVATIONS(B5, board, defenders)}
    assert replies.keys() == policy.keys()
    bounds = []
    for reply, (trial, ds) in replies.items():
        counts["second"] += 1
        leaf = policy[reply]
        if "repair" in leaf:
            assert reply == "Ha7" and leaf["repair"] == "Vb8"
            pivot, repaired = PRIOR["play"](B5, trial, ds, leaf["repair"])
            children = {name: (position, squares) for name, position, squares
                        in OBSERVATIONS(pivot, repaired, ds)}
            assert children.keys() == leaf["children"].keys()
            counts["third"] += len(children)
            bounds.append(2 + max(PRIOR["check_leaf"](pivot, position, squares,
                                                      leaf["children"][name])
                                  for name, (position, squares) in children.items()))
        else:
            bounds.append(PRIOR["check_leaf"](B5, trial, ds, leaf))
    return 46 + max(bounds)


def main():
    assert sys.flags.optimize == 0
    stage157 = load(PRIOR["OUTPUT"].name)
    states = {name: REPLAY(history) for name, history in stage157["histories"].items()}
    boards = {state[4] for state in states.values()}
    assert len(boards) == 1 and {state[1] for state in states.values()} == PRIOR["DEFENDERS"]
    reference = boards.pop()
    menu = {reply: (board, defenders)
            for reply, board, defenders in OBSERVATIONS(CELL("c5"), reference, PRIOR["DEFENDERS"])}
    assert len(menu) == 92
    existing = set(stage157["covered"])
    generate = sys.argv[1:] == ["--generate"]
    if generate:
        policies, failures = {}, {}
        for first in sorted(menu.keys() - existing - SKIP):
            board, defenders = menu[first]
            proof, error = build(first, board, defenders)
            if proof:
                policies[first] = proof
            else:
                failures[first] = error
    else:
        assert not sys.argv[1:]
        saved = load(OUTPUT.name)
        policies, failures = saved["policies"], saved["failed_tests"]
    pending = menu.keys() - existing - policies.keys()
    assert pending == failures.keys() | SKIP
    assert not policies.keys() & existing
    counts = Counter()
    bounds = {name: check(name, *menu[name], policy, counts)
              for name, policy in policies.items()}
    result = {"histories": stage157["histories"], "policies": policies,
              "covered_total": len(existing) + len(policies),
              "open": sorted(pending), "failed_tests": failures,
              "replay_counts": dict(counts), "deadlines": bounds}
    if generate:
        OUTPUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert saved == result
    print("New full-rule observations", len(policies), "out of", len(menu))
    print("Latest new deadline", max(bounds.values(), default=0), "counts", dict(counts))
    print("Open", len(pending), "reasons", Counter(failures.values()))
    print("Failures", failures)


if __name__ == "__main__":
    main()
