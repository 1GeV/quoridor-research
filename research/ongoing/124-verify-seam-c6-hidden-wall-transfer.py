"""Transfer the c6 continuations using either order of two observed B walls."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
EXACT = run_path(str(HERE / "120-verify-seam-exact-leaf-transfer.py"))
PROBE, RULES, GRAPH, CELL, SLOT, SLOT_MASK, CONFLICTS, MASK = (EXACT[key] for key in
    ("PROBE", "RULES", "GRAPH", "CELL", "SLOT", "SLOT_MASK", "CONFLICTS", "MASK"))
load, overlay, wall_mask, goal_component, square_mask = (EXACT[key] for key in
    ("read_json", "overlay", "wall_mask", "goal_component", "square_mask"))
C5, C6 = CELL("c5"), CELL("c6")


def board_mask(layout):
    return wall_mask(RULES["closed"](layout))


def valid_squares(closed, pivot, defenders):
    if not goal_component(closed, 9) & MASK[pivot]:
        return 0
    return defenders & goal_component(closed, 1)


def certify_leaf(pivot, layout, projected, wall, route):
    path = GRAPH["path_cells"](route)
    assert path[0] == pivot
    edges = GRAPH["path_edges"](path)
    if wall is not None:
        repaired = PROBE["wall"](pivot, layout, projected, wall)
        assert repaired is not None
        GRAPH["check_cuts"](repaired, edges, pivot, projected)
        enlarged = GRAPH["project"](projected, pivot, RULES["closed"](repaired))
    else:
        repaired, enlarged = layout, projected
    GRAPH["verify_finish"](repaired, path, enlarged, b_has_walls=True)
    return (board_mask(layout), square_mask(projected), wall, wall_mask(edges),
            2 * len(path) - 3 + 2 * bool(wall))


def reference_policy(initial, defenders):
    prior = load("111-seam-vb4-win-check.json")["policy"]
    verified = {}
    for first, layout, possible in PROBE["replies"](C6, initial, defenders):
        if first == "pawn":
            continue
        source = prior[first]
        action = source["A_second"]
        if action[0] in "HV":
            pivot = C6
            child = PROBE["wall"](C6, layout, possible, action)
            assert child is not None
            own = action
            traversed = (0, 0)
        else:
            pivot = CELL(action)
            assert pivot in GRAPH["neighbors"](C6, RULES["closed"](layout)) and pivot not in possible
            child, own = layout, None
            traversed = wall_mask(GRAPH["path_edges"]((C6, pivot)))
        replies = {}
        for reply, final, squares in PROBE["replies"](pivot, child, possible):
            wall, route = source["B_second_observations"][reply]
            replies[reply] = certify_leaf(pivot, final, squares, wall, route)
        verified[first] = (pivot, board_mask(child), square_mask(possible), own, traversed, replies)
    return verified


def cuts(first, second):
    return bool(first[0] & second[0] or first[1] & second[1])


@lru_cache(maxsize=30000)
def placement_safe(current, pivot, defenders, wall):
    eligible = valid_squares(current, pivot, defenders)
    if not eligible:
        return True
    new = overlay(current, SLOT_MASK[wall])
    return eligible == valid_squares(new, pivot, eligible)


def leaf_transfers(data, pivot, hidden):
    ref, defenders, own, route, bound = data
    deletions = SLOT_MASK[hidden]
    current = overlay(ref, deletions)
    if cuts(deletions, route) or (own and own != hidden and hidden in CONFLICTS[own]):
        return not valid_squares(current, pivot, defenders)
    return own is None or own == hidden or placement_safe(current, pivot, defenders, own)


def transfer(source, hidden, visible_current):
    pivot, _, defenders, own, traversed, replies = source
    deletions = SLOT_MASK[hidden]
    if not valid_squares(visible_current, C6, defenders):
        return True
    if cuts(deletions, traversed):
        return False
    if own == hidden:
        return leaf_transfers(replies["pawn"], pivot, hidden)
    if own is not None and (hidden in CONFLICTS[own]
                            or not placement_safe(visible_current, C6, defenders, own)):
        return False
    return all(leaf_transfers(data, pivot, hidden) for reply, data in replies.items()
               if reply == "pawn" or hidden not in CONFLICTS[reply])


def main():
    assert not sys.flags.optimize
    audit = load("113-seam-two-wall-pawn-transfer-check.json")
    state = PROBE["R"]["BASE"]["REPLAY"](audit["prefix"])
    base = state[4]
    blocked = RULES["closed"](base)
    defenders = {state[1]}
    for _ in range(4):
        defenders = {q for p in defenders for q in GRAPH["neighbors"](p, blocked)}
    assert len(defenders) == 15 and defenders.isdisjoint({C5, C6})
    layout = GRAPH["add_wall"](base, "Vb4")
    policies = reference_policy(layout, defenders)
    assert sum(len(entry[-1]) for entry in policies.values()) == 5884
    proofs = {}
    open_rows = {}
    cache = {}
    bound = max(data[-1] for entry in policies.values() for data in entry[-1].values()) + 4
    total = 0
    for row in audit["layout_audit"]:
        if row["first_A_start"] != "c6":
            continue
        early = next(w for w in row["walls"] if w != "Vb4")
        actual = GRAPH["add_wall"](layout, early)
        assert C6 in GRAPH["neighbors"](C5, RULES["closed"](actual))
        good, missed = {}, []
        for third, child, projected in PROBE["replies"](C6, actual, defenders):
            if third == "pawn":
                continue
            total += 1
            key = tuple(sorted((early, third)))
            if key not in cache:
                current = board_mask(child)
                cache[key] = next((visible for visible, hidden in ((early, third), (third, early))
                                   if visible in policies and transfer(policies[visible], hidden, current)), None)
            visible = cache[key]
            if visible is None:
                missed.append(third)
            else:
                good[third] = visible
        if missed:
            open_rows[early] = sorted(missed)
        proofs[early] = good

    assert len(proofs) == 75
    summary = {"reference_leaves": 5884, "wall_observations": total, "covered_layouts": 75 - len(open_rows),
               "unresolved_layouts": len(open_rows), "unresolved_wall_triples": len({tuple(sorted((a, b)))
                for a, replies in open_rows.items() for b in replies}), "wall_branch_bound_from_turn_54": bound}
    output = {"prefix": audit["prefix"], "summary": summary, "reference_choices": proofs,
              "open_early_wall_replies": open_rows}
    (HERE / "124-seam-c6-hidden-wall-transfer-check.json").write_text(
        json.dumps(output, separators=(",", ":")) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    print("Open reply distribution", Counter(w for r in open_rows.values() for w in r))


if __name__ == "__main__":
    main()

