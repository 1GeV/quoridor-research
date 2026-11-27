"""Verify new H(a,7) policies with an adaptive choice of route."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
PREVIOUS = run_path(str(HERE / "144-verify-seam-ha7-triples.py"))
GUIDE = PREVIOUS["GUIDE"]
PROBE, GRAPH, RULES, CELL, B5 = (
    PREVIOUS[key] for key in ("PROBE", "GRAPH", "RULES", "CELL", "B5")
)
load, add = GUIDE["load"], GUIDE["add"]
OUTPUT = HERE / "145-seam-ha7-contact-repairs-check.json"
WEST = GUIDE["WEST"]
CENTRAL_BYPASS = "b5 b6 c6 c7 c8 c9"
EXTRA_ROUTES = (
    ("Hc5", WEST),
    (None, CENTRAL_BYPASS),
    ("Hc5", CENTRAL_BYPASS),
    (None, "b5 b6 b7 a7 a6 b6 c6 c7 c8 c9"),
)


def check_leaf(layout, possible, reference, keep_wall):
    checked = GUIDE["grouped_leaf"](layout, possible, reference, keep_wall)
    if checked is not None:
        return checked
    common = GUIDE["select_fixed"](layout, possible, EXTRA_ROUTES, keep_wall)
    if common is not None:
        return common, 0
    bound = adaptive = 0
    for b in sorted(possible):
        leaf = GUIDE["grouped_leaf"](layout, {b}, reference, keep_wall)
        if leaf is None:
            candidate = GUIDE["select_fixed"](layout, {b}, EXTRA_ROUTES, keep_wall)
            if candidate is None:
                return None
            leaf = candidate, 0
        bound = max(bound, leaf[0])
        adaptive += leaf[1]
    return bound, adaptive


def verify_guard(layout, defenders, guard, reference):
    guarded = PROBE["wall"](B5, layout, defenders, guard)
    if guarded is None:
        return None, "guard illegal"
    closed = RULES["closed"](guarded)
    bound = observations = ranks = 0
    for reply, board, possible in PROBE["replies"](B5, guarded, defenders):
        keep_wall = reply == "pawn"
        if keep_wall:
            possible = {q for b in defenders for q in RULES["movable"](b, B5, closed)}
        result = check_leaf(board, possible, reference.get(reply), keep_wall)
        assert GUIDE["RANK"].cache_info().misses <= PREVIOUS["PAWN_CHECK_CAP"]
        if result is None:
            return None, reply
        rank, used = result
        bound = max(bound, 2 + rank)
        observations += 1
        ranks += used
    return {"A_wall": guard, "deadline": 56 + bound, "observations": observations,
            "adaptive_pawn_leaves": ranks}, None


def main():
    assert sys.flags.optimize == 0
    old = load(PREVIOUS["OUTPUT"].name)
    source = load("112-seam-vb6-final-one-wall-check.json")
    assert old["prefix"] == source["prefix"]
    root = GUIDE["PRIOR"]["TRANSFER"]["BASE"]["REPLAY"](old["prefix"])
    closed = RULES["closed"](root[4])
    defenders = {root[1]}
    for _ in range(4):
        defenders = {dest for b in defenders for dest in GRAPH["neighbors"](b, closed)}
    assert len(defenders) == 15
    reference = source["response_to_Ha7"]["elsewhere"]["B_observations"]
    proven, failed = {}, {}
    for key, failure in old["failed"].items():
        triple = key.split("/")
        assert len(triple) == 3 and "Ha7" in triple
        layout = root[4]
        for wall in triple:
            layout = add(layout, wall)
        possible = defenders & RULES["goal_component"](layout, 1)
        assert B5 in RULES["goal_component"](layout, 9) and possible
        guards = ("Ha8", "Va8") if failure == "guard illegal" else ("Vb8",)
        for guard in guards:
            result, reason = verify_guard(layout, possible, guard, reference)
            if result is not None:
                proven[key] = result
                break
        else:
            failed[key] = reason
    assert len(proven) + len(failed) == len(old["failed"])
    residual = {}
    for pair, pending in old["remaining_pairs"].items():
        missing = [reply for reply in pending
                   if "/".join(sorted((*pair.split("/"), reply))) not in proven]
        if missing:
            residual[pair] = missing
    closed_pairs = sorted(old["remaining_pairs"].keys() - residual.keys())
    remaining_triples = {tuple(sorted((*pair.split("/"), reply)))
                         for pair, pending in residual.items() for reply in pending}
    assert len(remaining_triples) == old["remaining_triples"] - len(proven)
    result = {"prefix": old["prefix"], "proved": proven, "failed": failed,
              "new_parent_pairs": closed_pairs, "remaining_pairs": residual,
              "remaining_triples": len(remaining_triples),
              "overall_two_wall_coverage": old["overall_two_wall_coverage"] + len(closed_pairs)}
    if sys.argv[1:] == ["--record"]:
        OUTPUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert not sys.argv[1:]
        assert load(OUTPUT.name) == result
    deadlines = Counter(record["deadline"] for record in proven.values())
    print("Wins", len(proven), "deadlines", sorted(deadlines.items()))
    print("New parent pairs", len(closed_pairs), "coverage", result["overall_two_wall_coverage"],
          "remaining triples", len(remaining_triples))
    print("Remaining failures", Counter(failed.values()))


if __name__ == "__main__":
    main()
