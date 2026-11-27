"""Complete V(b,4) and V(b,5) after the three c5 approaches."""
from collections import Counter
from functools import lru_cache
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
PREVIOUS = run_path(str(HERE / "158-verify-d5-b5-common-routes.py"))
PRIOR = PREVIOUS["PRIOR"]
GRAPH, RULES, CELL, NAME, REPLAY, load, PROBE = (
    PRIOR[key] for key in ("GRAPH", "RULES", "CELL", "NAME", "REPLAY", "load", "PROBE")
)
OBSERVATIONS = PRIOR["observations"]
C5, C6 = map(CELL, ("c5", "c6"))
OUTPUT = HERE / "159-d5-pawn-menu-complete-check.json"
LEAF_CALLS = Counter()
GUARDS = (None, "Ha7", "Ha8", "Va7", "Vb8", "Hb7", "Hb8", "Va8", "Vb7")
BASE_ROUTES = {
    "b6": ("b6 b7 b8 b9", "b6 b7 a7 a8 a9", "b6 b7 a7 a8 b8 c8 c9",
           "b6 b7 c7 c8 c9", "b6 b7 b8 c8 c9", "b6 c6 c7 c8 c9"),
    "c6": ("c6 c7 c8 c9", "c6 c7 c8 b8 a8 a9", "c6 c7 b7 b8 b9",
           "c6 c7 b7 a7 a8 a9", "c6 c7 b7 a7 a8 b8 c8 c9", "c6 c7 c8 b8 b9"),
    "c7": ("c7 c8 c9", "c7 c8 b8 a8 a9", "c7 b7 a7 a8 a9",
           "c7 b7 b8 b9", "c7 b7 b8 c8 c9"),
}


@lru_cache(maxsize=6000)
def direct(pivot, board, defenders):
    LEAF_CALLS["total"] += 1
    assert LEAF_CALLS.total() <= 22000
    for route in BASE_ROUTES[NAME(pivot)]:
        for wall in GUARDS:
            try:
                PRIOR["verify_route"](pivot, board, defenders, (wall, route))
            except AssertionError:
                continue
            return [wall, route]
    option = PROBE["finish"](pivot, board, defenders, 9)
    return list(option) if option is not None else None


def leaf(pivot, board, defenders):
    if plan := direct(pivot, board, frozenset(defenders)):
        return {"plan": plan}
    by_square = {}
    for b in sorted(defenders):
        option = direct(pivot, board, frozenset({b}))
        if option is None:
            return None
        by_square[NAME(b)] = option
    return {"by_B_square": by_square}


def preferences(cut, second):
    if cut == "Vb4":
        if second == "Vb6":
            return ("Ha7", "c7", "Ha8", "Va7")
        if second == "Ha7":
            return ("c7", "b6", "Ha8", "Va7")
        return ("b6", "Ha7", "c7", "Ha8", "Va7")
    if second in {"Hb7", "Hc7"}:
        return ("Ha8", "c7", "Ha7", "Va7")
    if second == "Ha7":
        return ("c7", "Ha8", "Va7", "Vb8")
    return ("Ha7", "c7", "Ha8", "Va7", "Vb8")


def exchange(cut, second, board, defenders, saved, generate, counts):
    if generate:
        immediate = leaf(C6, board, defenders)
        if immediate is not None:
            saved = {"direct": immediate}
    if saved is not None and "direct" in saved:
        return saved, PRIOR["check_leaf"](C6, board, defenders, saved["direct"])
    if generate:
        for action in preferences(cut, second):
            try:
                pivot, prepared = PRIOR["play"](C6, board, defenders, action)
            except AssertionError:
                continue
            plans = {}
            for name, child, possible in OBSERVATIONS(pivot, prepared, defenders):
                option = leaf(pivot, child, possible)
                if option is None:
                    break
                plans[name] = option
            else:
                saved = {"action": action, "replies": plans}
                break
        else:
            raise AssertionError((cut, second))
    pivot, prepared = PRIOR["play"](C6, board, defenders, saved["action"])
    replies = {name: (child, possible)
               for name, child, possible in OBSERVATIONS(pivot, prepared, defenders)}
    assert replies.keys() == saved["replies"].keys()
    counts["last_exact_observations"] += len(replies)
    bound = 2 + max(PRIOR["check_leaf"](pivot, child, possible, saved["replies"][name])
                    for name, (child, possible) in replies.items())
    return saved, bound


def main():
    assert sys.flags.optimize == 0
    first_checks = load(PRIOR["OUTPUT"].name)
    earlier = load(PREVIOUS["OUTPUT"].name)
    assert first_checks["histories"] == earlier["histories"]
    states = {REPLAY(history) for history in earlier["histories"].values()}
    boards = {state[4] for state in states}
    assert len(boards) == 1 and {state[1] for state in states} == PRIOR["DEFENDERS"]
    menu = {name: (board, defenders) for name, board, defenders
            in OBSERVATIONS(C5, boards.pop(), PRIOR["DEFENDERS"])}
    assert len(menu) == 92
    covered = set(first_checks["covered"]) | earlier["policies"].keys()
    remaining = sorted(menu.keys() - covered)
    assert remaining == earlier["open"] == ["Vb4", "Vb5"]
    generate = sys.argv[1:] == ["--generate"]
    if not generate:
        assert not sys.argv[1:]
        saved = load(OUTPUT.name)
    proofs = {}
    deadlines = {}
    counts = Counter()
    for first in remaining:
        board, defenders = menu[first]
        pivot, board = PRIOR["play"](C5, board, defenders, "c6")
        assert pivot == C6
        children = {}
        limits = []
        for second, trial, near in OBSERVATIONS(C6, board, defenders):
            counts["second_observations"] += 1
            plan, bound = exchange(first, second, trial, near,
                                   None if generate else saved["proofs"][first][second],
                                   generate, counts)
            children[second] = plan
            limits.append(bound)
        proofs[first] = children
        deadlines[first] = 46 + max(limits)

    result = {"histories": earlier["histories"], "proofs": proofs, "per_cut_deadline": deadlines,
              "completed_observations": len(menu), "replay_counts": dict(counts),
              "overall_deadline": max(*deadlines.values(), *earlier["deadlines"].values(),
                                      *first_checks["deadlines"].values())}
    if generate:
        OUTPUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert saved == result
    print("All 92 c5 observations covered after the three d5 pawn replies.")
    print("Cut deadlines", deadlines, "overall", result["overall_deadline"], "counts", dict(counts))


if __name__ == "__main__":
    main()
