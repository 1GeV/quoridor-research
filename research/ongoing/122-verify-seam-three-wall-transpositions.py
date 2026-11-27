"""Commuting immediate wall replies at b5 allows cross-pair proof reuse."""
from collections import Counter
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
LOCAL = run_path(str(HERE / "121-verify-seam-local-alternate-routes.py"))
EXACT = LOCAL["EXACT"]
PROBE, GRAPH, RULES, B5, SLOT, SLOT_MASK = (EXACT[k] for k in
    ("PROBE", "GRAPH", "RULES", "B5", "SLOT", "SLOT_MASK"))
read_json, overlay, compatible = (EXACT[k] for k in ("read_json", "overlay", "compatible"))
COUNT = Counter()


def prepare():
    state = EXACT["STAGE118"]["BASE"]["REPLAY"](EXACT["PREFIX"])
    ref = state[4]
    defenders = {state[1]}
    for _ in range(4):
        defenders = {q for p in defenders for q in GRAPH["neighbors"](p, RULES["closed"](ref))}
    menu = read_json("118-seam-hidden-wall-family-check.json")["B_wall_policy"]
    observations = {reply: (board, possible) for reply, board, possible
                    in PROBE["replies"](B5, ref, defenders) if reply != "pawn"}
    assert observations.keys() == menu.keys()
    leaves = {reply: EXACT["leaf"](*observations[reply], policy)
              for reply, policy in menu.items() if reply != "Ha7"}
    board, possible = observations["Ha7"]
    EXACT["PRIOR"]["pocket_check"](board, possible)
    guarded = GRAPH["add_wall"](board, "Vb8")
    responses = menu["Ha7"]["responses"]
    after_ha7 = {reply: EXACT["leaf"](board, squares, responses[reply])
                 for reply, board, squares in PROBE["replies"](B5, guarded, possible)}
    assert after_ha7.keys() == responses.keys()
    return observations, leaves, after_ha7


def proves_branch(reply, hidden, hidden_mask, leaves, after_ha7):
    def proved(entry):
        return EXACT["feasible_leaf"](entry, hidden, hidden_mask, COUNT)

    if reply != "Ha7":
        return proved(leaves[reply])
    if "Vb8" in hidden:
        return proved(after_ha7["pawn"])
    if not compatible(hidden, "Vb8"):
        return False
    return all(proved(entry) for later, entry in after_ha7.items()
               if later == "pawn" or compatible(hidden, later))


def main():
    assert not sys.flags.optimize
    observations, leaves, after_ha7 = prepare()
    stage113 = read_json("113-seam-two-wall-pawn-transfer-check.json")
    stage120 = read_json("120-seam-exact-leaf-transfer-check.json")
    stage121 = read_json("121-seam-local-alternate-routes-check.json")
    pairs = [tuple(row["walls"]) for row in stage113["layout_audit"] if row["first_A_start"] == "b5"]
    pair_set = set(pairs)
    certified_pairs = set(map(tuple, stage120["covered_pairs"]))
    certified_pairs.update(tuple(key.split("/")) for key in stage121["new_wins"])
    assert certified_pairs <= pair_set and len(certified_pairs) == 2070

    # If a legal third placement occurs after b5 in either history, the
    # resulting board, A square, inventories, turn and B projection agree.
    # Independently of its order, compatibility removes the same triples.
    proven_triples = {}
    requirements = {}
    for pair in pairs:
        hidden = set(pair)
        mask = overlay(*(SLOT_MASK[wall] for wall in pair))
        required = {}
        for reply in observations:
            if not compatible(hidden, reply):
                continue
            triple = tuple(sorted((*pair, reply)))
            required[triple] = reply
            if triple in proven_triples:
                continue
            if pair in certified_pairs or proves_branch(reply, hidden, mask, leaves, after_ha7):
                proven_triples[triple] = (pair, reply)
        requirements[pair] = required

    new = {}
    remaining = {}
    for pair, required in requirements.items():
        missing = required.keys() - proven_triples.keys()
        if missing:
            remaining["/".join(pair)] = sorted(required[triple] for triple in missing)
        elif pair not in certified_pairs:
            new["/".join(pair)] = {reply: proven_triples[triple] for triple, reply in required.items()}
    unresolved_triples = set().union(*(required.keys() for required in requirements.values())) - proven_triples.keys()
    assert len(pairs) == len(certified_pairs) + len(new) + len(remaining)
    summary = {"b5_covered_before": len(certified_pairs), "b5_newly_covered": len(new),
               "b5_covered": len(pairs) - len(remaining), "b5_remaining": len(remaining),
               "three_wall_groups_proved": len(proven_triples), "three_wall_groups_open": len(unresolved_triples),
               "overall_two_wall_coverage": 157 + len(pairs) - len(remaining),
               "exact_leaf_wall_tests": COUNT["exact_leaf_wall_tests"]}
    report = {"prefix": EXACT["PREFIX"], "summary": summary, "new_proofs_from_wall_permutation": new,
              "remaining_pairs": remaining}
    (HERE / "122-seam-three-wall-transpositions-check.json").write_text(
        json.dumps(report, separators=(",", ":")) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()

