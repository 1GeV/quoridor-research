"""Extend the V(b,6), H(a,7) repair to a third defensive placement."""
from collections import Counter
from functools import lru_cache
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
PRIOR = run_path(str(HERE / "112-verify-seam-vb6-final-one-wall.py"))
RANK = run_path(str(HERE / "116-verify-seam-d3-full-win.py"))["bounded_pawn_win"]
PROBE, GRAPH, RULES, CELL, NAME = (
    PRIOR[key] for key in ("PROBE", "GRAPH", "RULES", "CELL", "NAME"))
B5, D4 = map(CELL, ("b5", "d4"))
GUARD = "Vb8"
STRIP = "b5 c5 c6 c7 c8 c9"
WEST = "b5 b6 b7 c7 c8 c9"
DETOUR = PRIOR["DETOUR"]
IGNORE = {"Vb8"}
OUTPUT = HERE / "143-seam-ha7-vb6-transfer-check.json"
PAWN_DEADLINE = 23


def load(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def add(layout, wall):
    return GRAPH["add_wall"](layout, wall)


def fixed_route(layout, defenders, plan, b_has_walls):
    guard, route = plan
    path = GRAPH["path_cells"](route)
    assert path[0] == B5
    if guard:
        layout = PROBE["wall"](B5, layout, defenders, guard)
        assert layout is not None
        if b_has_walls:
            GRAPH["check_cuts"](layout, GRAPH["path_edges"](path), B5, defenders)
        defenders = GRAPH["project"](defenders, B5, RULES["closed"](layout))
    GRAPH["verify_finish"](layout, path, defenders, b_has_walls)
    return 2 * len(path) - 3 + 2 * bool(guard)


def select_fixed(layout, defenders, plans, b_has_walls):
    for plan in plans:
        try:
            return fixed_route(layout, defenders, plan, b_has_walls)
        except AssertionError:
            continue
    return None


def grouped_leaf(layout, defenders, reference, b_has_walls):
    assert defenders and B5 not in defenders and all(b[1] > 1 for b in defenders)
    plans = [(None, STRIP), (None, DETOUR), (None, WEST)]
    if reference and "plan" in reference:
        plans.insert(0, reference["plan"])
    grouped = select_fixed(layout, defenders, plans, b_has_walls)
    if grouped is not None:
        return grouped, 0
    bound = exact = 0
    for b in sorted(defenders):
        options = plans
        if reference and "by_B_square" in reference:
            old_plan = reference["by_B_square"].get(NAME(b))
            if old_plan is not None:
                options = [old_plan, *plans]
        value = select_fixed(layout, {b}, options, b_has_walls)
        if value is None and not b_has_walls and b == D4:
            if RANK(B5, b, 0, layout, PAWN_DEADLINE):
                value = PAWN_DEADLINE
                exact += 1
        if value is None:
            return None
        bound = max(bound, value)
    return bound, exact


def verify_extra(reference, projected, extra, reference_replies):
    layout = add(reference, extra)
    assert B5 in RULES["goal_component"](layout, 9)
    defenders = projected & RULES["goal_component"](layout, 1)
    assert defenders and CELL("d3") not in defenders
    guarded = PROBE["wall"](B5, layout, defenders, GUARD)
    if guarded is None:
        return None, "guard"
    bound = rank_leaves = observations = 0
    for reply, board, possible in PROBE["replies"](B5, guarded, defenders):
        keep_walls = reply == "pawn"
        if keep_walls:
            closed = RULES["closed"](guarded)
            possible = {q for b in defenders for q in RULES["movable"](b, B5, closed)}
        result = grouped_leaf(board, possible, reference_replies.get(reply), keep_walls)
        if result is None:
            return None, reply
        finish, exact = result
        bound = max(bound, 2 + finish)
        rank_leaves += exact
        observations += 1
    return {"A_deadline_after_third_wall": bound, "observations": observations,
            "pawn_rank_leaves": rank_leaves}, None


def main():
    assert sys.flags.optimize == 0
    prior = load("122-seam-three-wall-transpositions-check.json")
    previous = load("126-seam-c6-complete-check.json")
    reference_certificate = load("112-seam-vb6-final-one-wall-check.json")
    prefix = prior["prefix"]
    assert prefix == previous["prefix"] == reference_certificate["prefix"] == PRIOR["PREFIX"]
    root = PRIOR["TRANSFER"]["BASE"]["REPLAY"](prefix)
    assert len(prefix) == 43
    layout = root[4]
    projected = {root[1]}
    for _ in range(4):
        projected = {q for b in projected for q in GRAPH["neighbors"](b, RULES["closed"](layout))}
    assert len(projected) == 15
    reference = add(add(layout, "Vb6"), "Ha7")
    old_pairs = prior["remaining_pairs"]
    extras = sorted({next(w for w in pair.split("/") if w != "Vb6")
                     for pair, replies in old_pairs.items()
                     if "Vb6" in pair.split("/") and "Ha7" in replies} - IGNORE)
    assert len(extras) == 70

    record = sys.argv[1:] == ["--record"]
    if not record:
        assert not sys.argv[1:]
        saved = load(OUTPUT.name)
    observed, failed = {}, {}
    reference_replies = reference_certificate["response_to_Ha7"]["elsewhere"]["B_observations"]
    for extra in extras:
        result, failure = verify_extra(reference, projected, extra, reference_replies)
        if result is not None:
            observed[extra] = result
        else:
            failed[extra] = failure
    new_triples = {frozenset(("Vb6", "Ha7", extra)) for extra in observed}
    assert len(new_triples) == len(observed)
    residual = {}
    for pair, pending in old_pairs.items():
        missing = [reply for reply in pending if frozenset((*pair.split("/"), reply)) not in new_triples]
        if missing:
            residual[pair] = missing
    new_pairs = sorted(old_pairs.keys() - residual.keys())
    new_total = previous["overall_two_wall_coverage"] + len(new_pairs)
    data = {"prefix": prefix, "new_triples_by_extra_wall": observed, "failed_tests": failed,
            "skipped_extras": sorted(IGNORE), "new_pair_keys": new_pairs,
            "overall_two_wall_coverage": new_total, "remaining_pairs": residual,
            "latest_A_win_in_new_third_wall_cases": 56 + max(
                info["A_deadline_after_third_wall"] for info in observed.values())}
    if record:
        OUTPUT.write_text(json.dumps(data, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert saved == data
    print("New wall triples", len(new_triples), "Closed parent pairs", len(new_pairs),
          "Total coverage", new_total, "/ 3139")
    print("Deadline", data["latest_A_win_in_new_third_wall_cases"],
          "Open test results", failed, "Pawn states", RANK.cache_info())


if __name__ == "__main__":
    main()
