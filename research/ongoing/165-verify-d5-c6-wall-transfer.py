"""Transfer the c6 continuation across a compatible earlier wall."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
TRANSFER = run_path(str(HERE / "164-verify-d5-reference-wall-transfer.py"))
REFERENCE = TRANSFER["PRIOR"]
CUTS = run_path(str(HERE / "159-verify-d5-pawn-menu-complete.py"))
GROUP = REFERENCE["GROUP"]
GRAPH, RULES, CELL, NAME, REPLAY, ACTIONS, load = (
    GROUP[key] for key in ("GRAPH", "RULES", "CELL", "NAME", "REPLAY", "ACTIONS", "load")
)
MASK, SLOT_MASK, CONFLICTS, overlay, goal_component, square_mask, wall_mask, intersects = (
    REFERENCE[key] for key in
    ("MASK", "SLOT_MASK", "CONFLICTS", "overlay", "goal_component", "square_mask", "wall_mask", "intersects")
)
C5, C6, F4 = map(CELL, ("c5", "c6", "f4"))
OUT = HERE / "165-d5-c6-wall-transfer-check.json"


def eligible(board, pivot, possible):
    if not goal_component(board, 9) & MASK[pivot]:
        return 0
    return goal_component(board, 1) & possible


def compile_leaf(pivot, board, possible, plan):
    bound = GROUP["check_leaf"](pivot, board, possible, plan)
    if "plan" in plan:
        cases = ((square_mask(possible), *REFERENCE["route_data"](plan["plan"])),)
    else:
        cases = tuple((MASK[b], *REFERENCE["route_data"](plan["by_B_square"][NAME(b)]))
                      for b in sorted(possible))
    return (pivot, REFERENCE["verify_mask"](board), cases), bound


def compile_reference(board, proof, cut, generate):
    branches = {}
    bounds = []
    counts = Counter()
    for reply, trial, possible in GROUP["observations"](C6, board, {F4}):
        assert F4 not in GRAPH["neighbors"](C6, RULES["closed"](trial))
        if generate:
            proof[reply], _ = CUTS["exchange"](cut, reply, trial, possible, None, True, counts)
        record = proof[reply]
        if "direct" in record:
            branches[reply], bound = compile_leaf(C6, trial, possible, record["direct"])
        else:
            action = record["action"]
            pivot, next_board = GROUP["play"](C6, trial, possible, action)
            assert not possible & ({pivot} | GRAPH["neighbors"](pivot, RULES["closed"](next_board)))
            subsequent = {}
            branch_bounds = []
            for later, next_trial, next_possible in GROUP["observations"](pivot, next_board, possible):
                leaf = record["replies"][later]
                subsequent[later], branch_bound = compile_leaf(pivot, next_trial, next_possible, leaf)
                branch_bounds.append(branch_bound)
            assert subsequent.keys() == record["replies"].keys()
            if action[0] in "HV":
                requirement = action
            else:
                requirement = wall_mask(GRAPH["path_edges"]((C6, pivot)))
            branches[reply] = {"board": REFERENCE["verify_mask"](trial),
                               "new_board": REFERENCE["verify_mask"](next_board),
                               "possible": square_mask(possible), "action": requirement,
                               "pivot": pivot, "replies": subsequent}
            bound = 2 + max(branch_bounds)
        bounds.append(bound)
    assert branches.keys() == proof.keys()
    return branches, max(bounds)


def compatible(hidden, reply):
    return reply == "pawn" or hidden not in CONFLICTS[reply]


def supports_leaf(entry, hidden):
    pivot, original, cases = entry
    extra = SLOT_MASK[hidden]
    board = overlay(original, extra)
    for projected, wall, route in cases:
        possible = eligible(board, pivot, projected)
        if not possible:
            continue
        if intersects(extra, route):
            return False
        if wall is not None and wall != hidden:
            if not compatible(hidden, wall):
                return False
            new_board = overlay(board, SLOT_MASK[wall])
            if eligible(new_board, pivot, possible) != possible:
                return False
    return True


def transfer(branches, hidden):
    extra = SLOT_MASK[hidden]
    if intersects(extra, wall_mask(GRAPH["path_edges"]((C5, C6)))):
        return "c6 cut"
    for reply, entry in branches.items():
        if not compatible(hidden, reply):
            continue
        if not isinstance(entry, dict):
            if not supports_leaf(entry, hidden):
                return reply
            continue
        board = overlay(entry["board"], extra)
        possible = eligible(board, C6, entry["possible"])
        if not possible:
            continue
        action = entry["action"]
        if isinstance(action, str):
            new_board = overlay(entry["new_board"], extra)
            if not compatible(hidden, action) or eligible(new_board, C6, possible) != possible:
                return reply + "/preparation"
        elif intersects(extra, action):
            return reply + "/approach edge"
        for later, result in entry["replies"].items():
            if compatible(hidden, later) and not supports_leaf(result, hidden):
                return reply + "/" + later
    return None


def main():
    assert sys.flags.optimize == 0
    prior = load(TRANSFER["OUTPUT"].name)
    prefix = prior["prefix"]
    root = REPLAY(prefix)
    assert len(prefix) == 41 and root[:4] == (CELL("d5"), F4, 1, (4, 5))
    menu = ACTIONS(root)
    generate = sys.argv[1:] == ["--generate"]
    if not generate:
        assert not sys.argv[1:]
        saved = load(OUT.name)
    newly, failed, references = {}, {}, {}
    for cut in ("Vb4", "Vb5"):
        position = ACTIONS(menu[cut])["c5"]
        assert position[:4] == (C5, F4, 1, (4, 4))
        proof = {} if generate else saved["reference_policies"][cut]
        reference, bound = compile_reference(position[4], proof, cut, generate)
        references[cut] = proof
        for key in prior["remaining_pairs"]:
            pair = key.split("/")
            if cut not in pair:
                continue
            other = next(wall for wall in pair if wall != cut)
            child = ACTIONS(position)[other]
            assert child[:4] == (C5, F4, 0, (4, 3))
            assert child[4] == GRAPH["add_wall"](position[4], other)
            result = transfer(reference, other)
            if result is None:
                assert isinstance(ACTIONS(child)["c6"], tuple)
                newly[key] = {"preferred": cut, "deadline": 46 + bound}
            else:
                failed[key] = result
    remaining = set(prior["remaining_pairs"]) - newly.keys()
    result = {"prefix": prefix, "reference_policies": references, "new_pairs": newly,
              "remaining_pairs": sorted(remaining), "failed_tests": failed,
              "total_covered_pairs": prior["total_covered_pairs"] + len(newly)}
    if generate:
        OUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert saved == result
    print("New wins", len(newly), "coverage", result["total_covered_pairs"],
          "remaining", len(remaining))
    print("c6 transfer failures", Counter(failed.values()),
          "new deadlines", Counter(info["deadline"] for info in newly.values()))


if __name__ == "__main__":
    main()
