"""Transfer one checked b5 policy across two walls already on the board."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
PRIOR = run_path(str(HERE / "162-verify-d5-va7-first-win.py"))
MENU = PRIOR["PRIOR"]["MENU"]
GROUP = PRIOR["GROUP"]
GRAPH, RULES, CELL, NAME, REPLAY, load, ACTIONS = (
    GROUP[key] for key in ("GRAPH", "RULES", "CELL", "NAME", "REPLAY", "load", "ACTIONS")
)
MASKS = run_path(str(HERE / "120-verify-seam-exact-leaf-transfer.py"))
MASK, SLOT_MASK, CONFLICTS = (MASKS[key] for key in ("MASK", "SLOT_MASK", "CONFLICTS"))
overlay, goal_component, square_mask, wall_mask, intersects = (
    MASKS[key] for key in ("overlay", "goal_component", "square_mask", "wall_mask", "intersects")
)
OUTPUT = HERE / "163-d5-hidden-pair-transfer-check.json"
PIVOT = CELL("b5")
PRE = CELL("c5")
DEFENDER = CELL("f4")
TRANSFER = GRAPH["EDGE"](PRE, PIVOT)


def encode_board(board):
    return wall_mask(RULES["closed"](board))


def verify_mask(board):
    mask = encode_board(board)
    for goal in (1, 9):
        assert goal_component(mask, goal) == square_mask(RULES["goal_component"](board, goal))
    return mask


def legal_defenders(board, possible):
    if not MASK[PIVOT] & goal_component(board, 9):
        return 0
    return possible & goal_component(board, 1)


def route_data(plan):
    wall, route = plan
    edges = GRAPH["path_edges"](GRAPH["path_cells"](route))
    return wall, wall_mask(edges)


def compile_leaf(board, defenders, leaf):
    proof = GROUP["check_leaf"](PIVOT, board, defenders, leaf)
    if "plan" in leaf:
        routes = ((square_mask(defenders), *route_data(leaf["plan"])),)
    else:
        options = leaf["by_B_square"]
        routes = tuple((MASK[b], *route_data(options[NAME(b)])) for b in sorted(defenders))
    return (verify_mask(board), routes), proof


def compile_menu(board, policy):
    compiled = {}
    bound = 0
    replies = {name: (child, ds) for name, child, ds in GROUP["observations"](PIVOT, board, {DEFENDER})}
    assert replies.keys() == policy.keys()
    assert DEFENDER not in GRAPH["neighbors"](PIVOT, RULES["closed"](board))
    for name, (child, defenders) in replies.items():
        leaf = policy[name]
        if "repair" not in leaf:
            compiled[name], cost = compile_leaf(child, defenders, leaf)
        else:
            assert name == "Ha7" and leaf["repair"] == "Vb8" and defenders == {DEFENDER}
            pivot, repaired = GROUP["play"](PIVOT, child, defenders, "Vb8")
            assert pivot == PIVOT and DEFENDER not in GRAPH["neighbors"](PIVOT, RULES["closed"](repaired))
            sub = {name: (layout, ds) for name, layout, ds in
                   GROUP["observations"](PIVOT, repaired, defenders)}
            assert sub.keys() == leaf["children"].keys()
            branches, costs = {}, []
            for reply, (layout, ds) in sub.items():
                branches[reply], branch_cost = compile_leaf(layout, ds, leaf["children"][reply])
                costs.append(branch_cost)
            compiled[name] = {"before": verify_mask(child), "after": verify_mask(repaired),
                              "children": branches}
            cost = 2 + max(costs)
        bound = max(bound, cost)
    return compiled, bound


def compatible(pair, wall):
    return wall == "pawn" or not CONFLICTS[wall] & pair


def supports_leaf(entry, pair, removed):
    board, routes = entry
    actual_board = overlay(board, removed)
    for targets, wall, route in routes:
        # If both the route and the placement survive, only the optional
        # placement's goal legality needs an exact look at the larger board.
        eligible = legal_defenders(actual_board, targets)
        if not eligible:
            continue
        if intersects(removed, route):
            return False
        if wall is not None and wall not in pair:
            if not compatible(pair, wall):
                return False
            repaired = overlay(actual_board, SLOT_MASK[wall])
            if legal_defenders(repaired, eligible) != eligible:
                return False
    return True


def transfer(policy, pair, counts):
    removed = (0, 0)
    for label in sorted(pair):
        removed = overlay(removed, SLOT_MASK[label])
    if intersects(removed, wall_mask({TRANSFER})):
        return "b5 cut"
    for name, node in policy.items():
        if not compatible(pair, name):
            continue
        counts["first_observations"] += 1
        if not isinstance(node, dict):
            if not supports_leaf(node, pair, removed):
                return name
            continue
        before = overlay(node["before"], removed)
        if not legal_defenders(before, MASK[DEFENDER]):
            continue
        if not compatible(pair, "Vb8"):
            return "Ha7: Vb8 unavailable"
        after = overlay(node["after"], removed)
        if not legal_defenders(after, MASK[DEFENDER]):
            return "Ha7: Vb8 loses a route"
        for reply, entry in node["children"].items():
            if compatible(pair, reply):
                counts["repair_observations"] += 1
                if not supports_leaf(entry, pair, removed):
                    return "Ha7/" + reply
    return None


def main():
    assert sys.flags.optimize == 0
    stage162 = load(PRIOR["OUT"].name)
    history = stage162["history"][:-1]
    root = REPLAY(history)
    assert len(history) == 41 and root[:4] == (CELL("d5"), DEFENDER, 1, (4, 5))
    reference = root[4]
    assert TRANSFER not in RULES["closed"](reference)
    assert DEFENDER != PIVOT
    generate = sys.argv[1:] == ["--generate"]
    if generate:
        leaf_menu, error = MENU["build"]("Ha1", reference, {DEFENDER})
        assert leaf_menu and error is None
    else:
        assert not sys.argv[1:]
        saved = load(OUTPUT.name)
        leaf_menu = saved["reference_policy"]
    compiled, b5_bound = compile_menu(reference, leaf_menu)
    assert len(compiled) == 92

    pairs = {}
    sequences = Counter()
    seen = {}
    for first, position in ACTIONS(root).items():
        if first[0] not in "HV" or first == "Vc4":
            continue
        at_c5 = ACTIONS(position)["c5"]
        for second, child in ACTIONS(at_c5).items():
            if second[0] not in "HV" or second == "Vc4":
                continue
            assert child[:4] == (PRE, DEFENDER, 0, (4, 3))
            sequences[first] += 1
            pair = frozenset((first, second))
            if pair in seen:
                assert seen[pair] == child[4]
            else:
                seen[pair] = child[4]
                verify_mask(child[4])
            if first != "Va7":
                pairs.setdefault(pair, set()).add(first)
    assert sum(sequences.values()) == 7780
    proved, failed = [], {}
    remaining_first = Counter()
    stats = Counter()
    for pair, firsts in sorted(pairs.items(), key=lambda item: sorted(item[0])):
        result = transfer(compiled, pair, stats)
        key = "/".join(sorted(pair))
        if result is None:
            proved.append(key)
        else:
            failed[key] = result
            remaining_first.update(firsts)
    solved = sorted(set(sequences) - remaining_first.keys() - {"Va7"})
    result = {
        "prefix": history, "reference_policy": leaf_menu,
        "first_wall_replies_newly_complete": solved,
        "paired_layouts": len(seen), "targeted_pairs": len(pairs),
        "verified_pairs": proved, "first_failed_tests": failed,
        "unresolved_by_first_wall": dict(remaining_first), "checks": dict(stats),
        "deadline_for_covered_pairs": 46 + b5_bound,
    }
    if generate:
        OUTPUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert result == saved
    print("Verified", len(proved), "of", len(pairs), "unordered pairs by half-turn", 46 + b5_bound)
    print("New first replies completely solved", len(solved), solved)
    print("Open paired layouts", len(failed), "failure counts", Counter(failed.values()))
    print("Exact goal tests for first and repair observations", dict(stats))


if __name__ == "__main__":
    main()
