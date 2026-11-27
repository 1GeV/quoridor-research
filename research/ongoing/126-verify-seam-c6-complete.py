"""Exact finite verification for the two remaining c6 wall triples."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
PRIOR = run_path(str(HERE / "125-verify-seam-c6-extra-wall-repairs.py"))
CONTACT = run_path(str(HERE / "116-verify-seam-d3-full-win.py"))
PROBE, GRAPH, RULES, CELL, C6, LOAD = (PRIOR[key] for key in
    ("PROBE", "GRAPH", "RULES", "CELL", "C6", "load"))
NAME = PROBE["NAME"]
ACTIONS = PROBE["R"]["BASE"]["ACTIONS"]
ROUTE = GRAPH["path_cells"]("c6 c5 c4 c3 b3 b4 b5 b6 b7")
NEAR = set(map(CELL, ("d4", "d6", "e5")))
TRIPLES = {("Hb7", "Vb6"): ("Ha8", "c6 c5 c4 c3 b3 b4 b5 b6 b7 a7 a8 b8 c8 c9"),
           ("Hc7", "Vb6"): ("Va7", "c6 c5 c4 c3 b3 b4 b5 b6 b7 b8 b9")}
WALKS = {"d4": ("e4", "e5", "d5", "d4"),
         "d6": ("f5", "e5", "d5", "d6"),
         "e5": ("e4", "f4", "e4", "e5")}
OUT = HERE / "126-seam-c6-complete-check.json"
COUNTS = Counter()


def pawn_replies(a, b, reserves, layout):
    return {NAME(dest): (a, dest, 0, reserves, layout) if dest[1] != 1 else "B-wins"
            for dest in RULES["movable"](b, a, RULES["closed"](layout))}


def defender_replies(a, b, reserves, layout):
    result = ACTIONS((a, b, 1, reserves, layout)) if reserves[1] else pawn_replies(a, b, reserves, layout)
    assert result
    return result


@lru_cache(maxsize=4096)
def pawn_finish(a, b, layout, route_cap):
    result = CONTACT["no_wall_finish"](a, b, layout, route_cap)
    return None if result is None else result[0]


@lru_cache(maxsize=4096)
def roof(state, exchange_depth=2):
    a, b, _, reserves, layout = state
    if not reserves[1]:
        return pawn_finish(a, b, layout, 5)
    result = CONTACT["finish_with_walls"](a, b, layout)
    if result is not None:
        return result[0]
    if exchange_depth:
        for dest in sorted(RULES["movable"](a, b, RULES["closed"](layout))):
            if dest[1] < 7:
                continue
            replies = defender_replies(dest, b, reserves, layout)
            bounds = []
            for child in replies.values():
                if not isinstance(child, tuple):
                    break
                bound = roof(child, exchange_depth - 1)
                if bound is None:
                    break
                bounds.append(bound)
            else:
                return 2 + max(bounds)
    return None


@lru_cache(maxsize=20000)
def corridor(state):
    a, b, _, reserves, layout = state
    COUNTS["corridor_states"] += 1
    assert COUNTS["corridor_states"] <= 50000
    if a == ROUTE[-1]:
        return roof(state)
    index = ROUTE.index(a)
    legal = set(RULES["movable"](a, b, RULES["closed"](layout)))
    for dest in reversed(ROUTE[index + 1:index + 3]):
        if dest not in legal:
            continue
        replies = defender_replies(dest, b, reserves, layout)
        bounds = []
        for label in sorted(replies, key=lambda action: (action[0] in "HV", action)):
            child = replies[label]
            if not isinstance(child, tuple):
                break
            bound = corridor(child)
            if bound is None:
                break
            bounds.append(bound)
        else:
            return 2 + max(bounds)
    if not reserves[1]:
        return pawn_finish(a, b, layout, 11)
    return None


def witness(prefix, wall, square):
    walk = WALKS[square]
    history = prefix + ["Vb4", "d4", walk[0], "d3", walk[1], "c3", walk[2],
                        "c4", walk[3], "c5", wall, "c6", "Vb6"]
    assert len(history) == 56
    return history


def main():
    assert not sys.flags.optimize
    stage124 = LOAD("124-seam-c6-hidden-wall-transfer-check.json")
    stage125 = LOAD("125-seam-c6-extra-wall-repairs-check.json")
    assert stage124["prefix"] == stage125["prefix"] == PROBE["PREFIX"]
    pending = stage125["remaining_pairs_and_replies"]
    assert {tuple(sorted((early, late))) for early, replies in pending.items()
            for late in replies} == TRIPLES.keys()
    results = {}
    for pair, board, defenders in PRIOR["cases"](stage124):
        if pair not in TRIPLES:
            continue
        assert NEAR <= defenders
        guard, route = TRIPLES[pair]
        far_bound = PRIOR["plan_bound"](board, defenders - NEAR, (guard, route))
        near_cases = {}
        for b in sorted(NEAR):
            history = witness(stage124["prefix"], pair[0], NAME(b))
            root = PROBE["R"]["BASE"]["REPLAY"](history)
            assert root == (C6, b, 0, (3, 1), board)
            bound = corridor(root)
            assert bound is not None, (pair, NAME(b))
            near_cases[NAME(b)] = {"bound_after_third_wall": bound, "history": history}
        results["/".join(pair)] = {"far_plan": [guard, route], "far_bound_after_third_wall": far_bound,
                                  "far_defender_squares": sorted(map(NAME, defenders - NEAR)),
                                  "near_cases": near_cases}
    assert len(results) == 2
    bound = max(max(row["far_bound_after_third_wall"],
                    *(record["bound_after_third_wall"] for record in row["near_cases"].values()))
                for row in results.values())
    result = {"prefix": stage124["prefix"], "cases": results, "corridor_states": COUNTS["corridor_states"],
              "latest_winning_half_turn_for_new_wall_cases": 56 + bound, "c6_layouts_covered": 75,
              "overall_two_wall_coverage": 2375}
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print("All 75 c6 layouts verified. New wall deadline", 56 + bound,
          "Corridor states checked", COUNTS["corridor_states"])


if __name__ == "__main__":
    main()

