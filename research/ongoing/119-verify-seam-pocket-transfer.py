"""Verify branch-specific transfer of the Stage 118 policy."""
from collections import Counter
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
STAGE118 = run_path(str(HERE / "118-verify-seam-hidden-wall-family.py"))
RULES, GRAPH, CELL, NAME, PREFIX, WALL_EDGES = (STAGE118[key] for key in
    ("RULES", "GRAPH", "CELL", "NAME", "PREFIX", "WALL_EDGES"))
B5, C5 = STAGE118["B5"], STAGE118["C5"]
PROBE = STAGE118["PROBE"]
PARSE = GRAPH["WALL"]
SLOTS = RULES["rules"]["SLOTS"]


def label(slot):
    return slot[0] + NAME(slot[1:])


def pocket_check(layout, defenders):
    pocket = {CELL(square) for square in ("a8", "a9", "b8", "b9")}
    wall = PARSE("Vb8")
    closed = RULES["closed"](layout)
    boundary = {GRAPH["EDGE"](p, q) for p in pocket
                for q in GRAPH["neighbors"](p, closed) - pocket}
    assert boundary == WALL_EDGES[wall]
    c8, c9 = CELL("c8"), CELL("c9")
    assert {q for p in pocket for q in GRAPH["neighbors"](p, closed) - pocket} == {c8, c9}
    assert c9 in GRAPH["neighbors"](c8, closed)
    direct = GRAPH["EDGE"](c8, c9)
    for other in SLOTS:
        if direct in WALL_EDGES[other] and RULES["compatible"](other, layout):
            assert not RULES["compatible"](wall, (other,))
    assert B5 not in pocket and defenders.isdisjoint(pocket)
    assert all(y > 1 for _, y in pocket)


def leaf_requirements(layout, defenders, record, conflicts):
    policy = STAGE118["ProtectedPolicy"]()
    candidate = record["A_wall"], record["route"]
    assert record == policy.route(layout, defenders, candidate)
    path = tuple(map(CELL, record["route"].split()))
    edges = set(GRAPH["path_edges"](path))
    if candidate[0] is not None:
        for witness in record["wall_witness"]["detours"]:
            edges.update(GRAPH["path_edges"](tuple(map(CELL, witness))))
    cuts = {label(slot) for slot in SLOTS if WALL_EDGES[slot] & edges}
    return cuts | conflicts.get(candidate[0], set())


def main():
    assert not sys.flags.optimize
    earlier = json.loads((HERE / "118-seam-hidden-wall-family-check.json").read_text(encoding="utf-8"))
    audit = json.loads((HERE / "113-seam-two-wall-pawn-transfer-check.json").read_text(encoding="utf-8"))
    assert earlier["prefix"] == audit["prefix"] == PREFIX
    state = STAGE118["BASE"]["REPLAY"](PREFIX)
    initial = state[4]
    base_closed = RULES["closed"](initial)
    defenders = {state[1]}
    for _ in range(4):
        defenders = {q for p in defenders for q in GRAPH["neighbors"](p, base_closed)}
    assert len(defenders) == 15 and defenders.isdisjoint({C5, B5})

    conflicts = {label(slot): {label(other) for other in SLOTS
                              if not RULES["compatible"](slot, (other,))}
                 for slot in SLOTS}
    menu = earlier["B_wall_policy"]
    observations = {reply: (board, squares) for reply, board, squares in PROBE["replies"](B5, initial, defenders)
                    if reply != "pawn"}
    assert observations.keys() == menu.keys()
    requirements = {}
    followups = {}
    first_bound = 0
    for reply, (layout, squares) in observations.items():
        record = menu[reply]
        if reply == "Ha7":
            assert record["A_wall"] == "Vb8"
            pocket_check(layout, squares)
            requirements[reply] = conflicts["Vb8"]
            guarded = PROBE["wall"](B5, layout, squares, "Vb8")
            assert guarded is not None
            second_replies = {action: (board, possible)
                              for action, board, possible in PROBE["replies"](B5, guarded, squares)}
            assert second_replies.keys() == record["responses"].keys()
            for action, (board, possible) in second_replies.items():
                followups[action] = leaf_requirements(board, possible, record["responses"][action], conflicts)
            assert record["bound"] == 2 + max(plan["bound"] for plan in record["responses"].values())
        else:
            requirements[reply] = leaf_requirements(layout, squares, record, conflicts)
        first_bound = max(first_bound, record["bound"])

    proven = []
    failures = Counter()
    for row in audit["layout_audit"]:
        if row["first_A_start"] != "b5":
            continue
        pair = set(row["walls"])
        for reply, forbidden in requirements.items():
            if pair & conflicts[reply]:
                continue
            if pair & forbidden:
                failures[reply] += 1
                break
            if reply == "Ha7":
                for second, banned in followups.items():
                    if second != "pawn" and pair & conflicts[second]:
                        continue
                    if pair & banned:
                        failures[f"{reply}/{second}"] += 1
                        break
                else:
                    continue
                break
        else:
            proven.append(tuple(sorted(pair)))
    assert len(proven) == 1333 and len(proven) + sum(failures.values()) == 2834
    assert set(map(tuple, earlier["early_pairs"])) <= set(proven)
    assert 2 + first_bound == 17
    result = {"prefix": PREFIX, "full_rule_layout_count": len(proven), "deadline": 79,
              "wall_reply_deadline": 54 + 2 + first_bound, "covered_pairs": proven,
              "first_failed_policy_tests": dict(sorted(failures.items()))}
    (HERE / "119-seam-pocket-transfer-check.json").write_text(json.dumps(result, indent=2) + "\n",
                                                             encoding="utf-8")
    print("Verified all future replies on 1,333 two-wall layouts. Immediate third-wall deadline 71.")


if __name__ == "__main__":
    main()

