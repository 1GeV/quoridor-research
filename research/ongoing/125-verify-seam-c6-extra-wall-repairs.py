"""Discharge seventeen of the nineteen extra c6 third-wall groups."""
from collections import Counter
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
PRIOR = run_path(str(HERE / "124-verify-seam-c6-hidden-wall-transfer.py"))
PROBE, RULES, GRAPH, CELL, C6, load = (PRIOR[key] for key in
    ("PROBE", "RULES", "GRAPH", "CELL", "C6", "load"))
CENTER = "c6 c7 c8 c9"
WEST = "c6 b6 b7 a7 a8 a9"
PLANS = {
    ("Ha7", "Va8"): (None, CENTER),
    ("Ha8", "Hc7"): (None, "c6 b6 b7 b8 c8 c9"),
    ("Ha8", "Vb6"): ("Vb8", CENTER),
    ("Ha8", "Vb7"): (None, CENTER),
    ("Ha8", "Vb8"): (None, CENTER),
    ("Hb7", "Hb8"): (None, WEST),
    ("Hb7", "Va8"): (None, WEST),
    ("Hb7", "Vb8"): (None, WEST),
    ("Hb8", "Hc7"): (None, WEST),
    ("Hb8", "Va8"): (None, WEST),
    ("Hb8", "Vb6"): ("Ha7", "c6 c7 c8 b8 a8 a9"),
    ("Hb8", "Vb7"): (None, WEST),
    ("Hc7", "Va8"): (None, WEST),
    ("Va8", "Vb6"): ("Ha7", CENTER),
    ("Va8", "Vb7"): ("Ha7", CENTER),
}
EXCHANGES = {("Hd5", "Vb6"): "Ha7", ("Vb6", "Vd5"): "Ha7"}
OUTPUT = HERE / "125-seam-c6-extra-wall-repairs-check.json"


def plan_bound(layout, defenders, plan):
    return PRIOR["certify_leaf"](C6, layout, defenders, *plan)[-1]


def cases(data):
    state = PROBE["R"]["BASE"]["REPLAY"](data["prefix"])
    initial = state[4]
    blocked = RULES["closed"](initial)
    defenders = {state[1]}
    for _ in range(4):
        defenders = {q for b in defenders for q in GRAPH["neighbors"](b, blocked)}
    needed = {tuple(sorted((early, third))) for early, replies in data["open_early_wall_replies"].items()
              for third in replies}
    assert len(needed) == 19
    for pair in sorted(needed):
        board = GRAPH["add_wall"](initial, "Vb4")
        for wall in pair:
            board = GRAPH["add_wall"](board, wall)
        ds = defenders & RULES["goal_component"](board, 1)
        assert ds and C6 in RULES["goal_component"](board, 9)
        yield pair, board, ds


def main():
    assert not sys.flags.optimize
    stage124 = load("124-seam-c6-hidden-wall-transfer-check.json")
    stage113 = load("113-seam-two-wall-pawn-transfer-check.json")
    assert stage124["prefix"] == stage113["prefix"] == PROBE["PREFIX"]
    prior = stage124["open_early_wall_replies"]
    generate = sys.argv[1:] == ["--generate"]
    if generate:
        stored = {}
    else:
        assert not sys.argv[1:]
        report = json.loads(OUTPUT.read_text(encoding="utf-8"))
        assert report["prefix"] == stage124["prefix"]
        stored = report["exchange_plans"]

    covered = {}
    observed, exact = Counter(), {}
    for pair, board, defenders in cases(stage124):
        key = "/".join(pair)
        if pair in PLANS:
            plan = PLANS[pair]
            covered[pair] = plan_bound(board, defenders, plan)
            exact[key] = {"plan": plan, "bound_after_third_wall": covered[pair]}
        elif pair in EXCHANGES:
            wall = EXCHANGES[pair]
            prepared = PROBE["wall"](C6, board, defenders, wall)
            assert prepared is not None
            branches = {reply: (child, ds) for reply, child, ds in PROBE["replies"](C6, prepared, defenders)}
            if generate:
                stored[key] = {reply: PROBE["finish"](C6, child, frozenset(ds), 8)
                               for reply, (child, ds) in branches.items()}
            assert branches.keys() == stored[key].keys()
            bounds = []
            for reply, (child, ds) in branches.items():
                plan = stored[key][reply]
                assert plan is not None, (pair, reply)
                bounds.append(plan_bound(child, ds, plan))
            observed[key] = len(bounds)
            covered[pair] = 2 + max(bounds)
            exact[key] = {"A_wall": wall, "bound_after_third_wall": covered[pair]}

    residual = {early: [reply for reply in replies if tuple(sorted((early, reply))) not in covered]
                for early, replies in prior.items()}
    residual = {early: replies for early, replies in residual.items() if replies}
    summary = {"newly_certified_groups": len(covered), "exchange_observations": observed,
               "c6_layouts_covered": 75 - len(residual), "c6_layouts_open": len(residual),
               "wall_branch_bound_from_turn_54": max(17, 2 + max(covered.values()))}
    assert residual == {"Hb7": ["Vb6"], "Hc7": ["Vb6"], "Vb6": ["Hb7", "Hc7"]}
    result = {"prefix": stage124["prefix"], "summary": summary, "resolved_groups": exact,
              "exchange_plans": stored, "remaining_pairs_and_replies": residual}
    if generate:
        OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    else:
        assert summary == report["summary"] and residual == report["remaining_pairs_and_replies"]
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()

