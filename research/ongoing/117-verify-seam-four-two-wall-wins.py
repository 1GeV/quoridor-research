"""Close immediate wall replies in the four exceptional two-wall layouts."""
from collections import Counter, defaultdict
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
CONTACT = run_path(str(HERE / "116-verify-seam-d3-full-win.py"))
PREVIOUS = CONTACT["PREVIOUS"]
STAGE_114 = PREVIOUS["STAGE_114"]
GRAPH, RULES, CELL, NAME, PROBE = (CONTACT[key] for key in
    ("GRAPH", "RULES", "CELL", "NAME", "PROBE"))
B7, B6 = CONTACT["B7"], CONTACT["B6"]
D4 = CELL("d4")
LOWER_ROUTE = "c4 c3 b3 b4 b5 b6 b7"


def supported_plan(pivot, layout, defenders):
    plan = PROBE["finish"](pivot, layout, frozenset(defenders), 10)
    if plan is not None:
        return {"plan": plan,
                "bound": STAGE_114["path_plan"](pivot, layout, defenders, plan)}
    partition = {}
    for defender in sorted(defenders):
        plan = PROBE["finish"](pivot, layout, frozenset({defender}), 10)
        assert plan is not None, (NAME(pivot), NAME(defender))
        partition[NAME(defender)] = {"plan": plan,
            "bound": STAGE_114["path_plan"](pivot, layout, {defender}, plan)}
    return {"by_B_square": partition, "bound": max(row["bound"] for row in partition.values())}


def lower_layers(layout):
    path = GRAPH["path_cells"](LOWER_ROUTE)
    closed = RULES["closed"](layout)
    assert not GRAPH["path_edges"](path) & closed
    defenders = [{D4}, set()]

    def pawn_moves(points, pivot):
        adjacent = GRAPH["neighbors"](pivot, closed)
        one = {q for b in points for q in GRAPH["neighbors"](b, closed) if q != pivot}
        two = {q for b in points & adjacent for q in adjacent if q != b}
        return one | two

    for index, (a, pivot) in enumerate(zip(path, path[1:])):
        possible = set.union(*defenders)
        assert not {a, pivot} & possible and all(q[1] > 1 for q in possible)
        if pivot != B7:
            suffix = GRAPH["path_edges"](path[index + 1:])
            GRAPH["check_cuts"](layout, suffix, pivot, defenders[0])
        defenders = [pawn_moves(defenders[0], pivot),
                     pawn_moves(defenders[1], pivot) | defenders[0]]
    assert all(B7 not in layer and all(b[1] > 1 for b in layer) for layer in defenders)
    return defenders


def main():
    assert not sys.flags.optimize
    prior = json.loads(STAGE_114["OUTPUT"].read_text(encoding="utf-8"))
    base = PROBE["R"]["BASE"]["REPLAY"](prior["prefix"])
    reference = base[4]
    closed = RULES["closed"](reference)
    defenders = {base[1]}
    for _ in range(4):
        defenders = {q for b in defenders for q in GRAPH["neighbors"](b, closed)}
    contact = PROBE["R"]["BASE"]["REPLAY"](prior["repairs"]["Hc5/Vb4"]["remaining_history"])
    old_layers = CONTACT["reachable_layers"](contact)
    comparisons = defaultdict(set)
    approvals = {}
    initial_counts = Counter()
    for pair, info in prior["repairs"].items():
        layout = reference
        for label in pair.split("/"):
            layout = GRAPH["add_wall"](layout, label)
        projected = defenders & RULES["goal_component"](layout, 1)
        action = info["A_first"]
        if action[0] in "HV":
            pivot = CELL("c5")
            layout = PROBE["wall"](pivot, layout, projected, action)
            assert layout is not None
        else:
            pivot = CELL(action)
            assert pivot in GRAPH["neighbors"](CELL("c5"), RULES["closed"](layout)) and pivot not in projected
        plans = {}
        for reply, child, initial_b in PROBE["replies"](pivot, layout, projected):
            if reply == "pawn":
                continue
            initial_counts[pair] += 1
            if pair == "Hc5/Vb4" and D4 in initial_b:
                one, two = lower_layers(child)
                for b in one - old_layers[1]:
                    if b in RULES["goal_component"](child, 1) and B7 in RULES["goal_component"](child, 9):
                        comparisons[(1, child)].add(b)
                for _, final in RULES["wall_layouts"](child):
                    if B7 in RULES["goal_component"](final, 9):
                        comparisons[(2, final)].update((two - old_layers[2]) & RULES["goal_component"](final, 1))
                others = initial_b - {D4}
                plans[reply] = {"d4": LOWER_ROUTE, "other_defenders": supported_plan(pivot, child, others),
                                "B_squares_after_b7_by_reserve": [sorted(map(NAME, two)), sorted(map(NAME, one))]}
            else:
                plans[reply] = supported_plan(pivot, child, initial_b)
        approvals[pair] = plans

    new_cases = Counter()
    extra_bound = 0
    for (spent, layout), squares in comparisons.items():
        for b in squares:
            new_cases[spent] += 1
            solution = (CONTACT["finish_with_walls"](B7, b, layout) if spent == 1
                        else CONTACT["no_wall_finish"](B7, b, layout, 7))
            assert solution is not None, (spent, NAME(b), layout)
            extra_bound = max(extra_bound, solution[0])
    assert initial_counts == {"Ha8/Vb5": 68, "Va7/Vb5": 72, "Va8/Vb5": 71, "Hc5/Vb4": 76}
    # The most expensive finish already allowed by Stage 116 takes 19 half-turns.
    assert extra_bound <= 19
    result = {"prefix": prior["prefix"], "immediate_wall_reply_counts": initial_counts,
              "new_b7_cases_by_B_walls_spent": new_cases, "new_b7_max_bound": extra_bound,
              "policies": approvals, "uniform_deadline": 87}
    (HERE / "117-seam-four-two-wall-wins-check.json").write_text(json.dumps(result, separators=(",", ":")) + "\n",
                                                              encoding="utf-8")
    print("Verified", dict(initial_counts), "new endpoint pairs", dict(new_cases), "extra bound", extra_bound)


if __name__ == "__main__":
    main()

