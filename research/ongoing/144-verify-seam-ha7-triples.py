"""Replay guarded finishes for unresolved triples containing H(a,7)."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
GUIDE = run_path(str(HERE / "143-verify-seam-ha7-vb6-transfer.py"))
PROBE, GRAPH, RULES, CELL, B5 = (
    GUIDE[key] for key in ("PROBE", "GRAPH", "RULES", "CELL", "B5")
)
load, add = GUIDE["load"], GUIDE["add"]
OUTPUT = HERE / "144-seam-ha7-triples-check.json"
PAWN_CHECK_CAP = 600000


def guard_test(layout, defenders, guard, reference):
    guarded = PROBE["wall"](B5, layout, defenders, guard)
    if guarded is None:
        return None, "guard illegal"
    bound = ranks = observations = 0
    closed = RULES["closed"](guarded)
    for reply, board, possible in PROBE["replies"](B5, guarded, defenders):
        keep_walls = reply == "pawn"
        if keep_walls:
            possible = {q for b in defenders for q in RULES["movable"](b, B5, closed)}
        checked = GUIDE["grouped_leaf"](board, possible, reference.get(reply), keep_walls)
        assert GUIDE["RANK"].cache_info().misses <= PAWN_CHECK_CAP
        if checked is None:
            return None, reply
        cost, exact = checked
        bound = max(bound, 2 + cost)
        ranks += exact
        observations += 1
    return {"A_wall": guard, "deadline": 56 + bound, "observations": observations,
            "adaptive_pawn_leaves": ranks}, None


def main():
    assert sys.flags.optimize == 0
    prior = load("143-seam-ha7-vb6-transfer-check.json")
    source = load("112-seam-vb6-final-one-wall-check.json")
    assert prior["prefix"] == source["prefix"]
    root = GUIDE["PRIOR"]["TRANSFER"]["BASE"]["REPLAY"](prior["prefix"])
    projected = {root[1]}
    for _ in range(4):
        projected = {dest for b in projected
                     for dest in GRAPH["neighbors"](b, RULES["closed"](root[4]))}
    assert len(projected) == 15
    previous = prior["remaining_pairs"]
    triples = {tuple(sorted((*pair.split("/"), reply)))
               for pair, pending in previous.items() for reply in pending}
    targets = sorted(triple for triple in triples if "Ha7" in triple)
    assert len(triples) == 1319 and len(targets) == 356
    reference = source["response_to_Ha7"]["elsewhere"]["B_observations"]
    proved, failures = {}, {}
    for triple in targets:
        layout = root[4]
        for wall in triple:
            layout = add(layout, wall)
        key = "/".join(triple)
        defenders = projected & RULES["goal_component"](layout, 1)
        if B5 not in RULES["goal_component"](layout, 9) or not defenders:
            proved[key] = {"legal_arrival": False}
            continue
        guard = "Ha8" if "Vb8" in triple else "Vb8"
        checked, failure = guard_test(layout, defenders, guard, reference)
        if checked is None:
            failures[key] = failure
        else:
            proved[key] = checked

    residual = {}
    for pair, pending in previous.items():
        missing = [reply for reply in pending
                   if "/".join(sorted((*pair.split("/"), reply))) not in proved]
        if missing:
            residual[pair] = missing
    new_pairs = sorted(previous.keys() - residual.keys())
    remaining_triples = {tuple(sorted((*pair.split("/"), reply)))
                         for pair, pending in residual.items() for reply in pending}
    assert len(remaining_triples) == len(triples) - len(proved)
    result = {"prefix": prior["prefix"], "proved": proved, "failed": failures,
              "new_parent_pairs": new_pairs, "remaining_pairs": residual,
              "remaining_triples": len(remaining_triples),
              "overall_two_wall_coverage": prior["overall_two_wall_coverage"] + len(new_pairs)}
    if sys.argv[1:] == ["--record"]:
        OUTPUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert not sys.argv[1:]
        assert load(OUTPUT.name) == result
    deadlines = Counter(value["deadline"] for value in proved.values() if "deadline" in value)
    print("Groups checked", len(targets), "proved", len(proved), "deadlines", sorted(deadlines.items()))
    print("Remaining failures by reply", Counter(failures.values()))
    print("New parent pairs", len(new_pairs), "remaining groups", len(remaining_triples),
          "coverage", result["overall_two_wall_coverage"], "/ 3139")
    print("Adaptive pawn states", GUIDE["RANK"].cache_info())


if __name__ == "__main__":
    main()
