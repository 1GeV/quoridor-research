"""Transfer c6 and preparatory-wall continuations from four reference layouts."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
PRIOR = run_path(str(HERE / "166-verify-d5-more-reference-walls.py"))
TRANSFER = PRIOR["PRIOR"]
GROUP = TRANSFER["GROUP"]
GRAPH, RULES, CELL, NAME, REPLAY, load, ACTIONS, PROBE = (
    GROUP[key] for key in ("GRAPH", "RULES", "CELL", "NAME", "REPLAY", "load", "ACTIONS", "PROBE")
)
C5, F4 = map(CELL, ("c5", "f4"))
OUTPUT = HERE / "167-d5-four-major-references-check.json"
REFERENCES = {
    "Ha7": ("c6",),
    "Hb8": ("c6", "Ha7"),
    "Hd5": ("Vb8",),
    "Vb6": ("Ha8",),
}


def leaf(pivot, board, possible, alternatives):
    if alternatives is not None:
        prefer = alternatives.get("plan")
        if prefer:
            try:
                GROUP["verify_route"](pivot, board, possible, prefer)
                return {"plan": prefer}
            except AssertionError:
                pass
    plan = PROBE["finish"](pivot, board, frozenset(possible), 10)
    if plan is not None:
        return {"plan": list(plan)}
    plans = {}
    for position in sorted(possible):
        plan = PROBE["finish"](pivot, board, frozenset({position}), 10)
        assert plan is not None, (NAME(pivot), NAME(position), board)
        plans[NAME(position)] = list(plan)
    return {"by_B_square": plans}


def compile_policy(state, move, proof, generate, suggested):
    pivot, prepared = GROUP["play"](C5, state[4], {F4}, move)
    assert F4 not in {pivot} | GRAPH["neighbors"](pivot, RULES["closed"](prepared))
    replies = {}
    bounds = []
    for label, board, possible in GROUP["observations"](pivot, prepared, {F4}):
        if generate:
            proof[label] = leaf(pivot, board, possible, suggested.get(label))
        plan = proof[label]
        replies[label], child_bound = TRANSFER["compile_leaf"](pivot, board, possible, plan)
        bounds.append(child_bound)
    assert replies.keys() == proof.keys()
    return replies, max(bounds) + 2


def main():
    assert sys.flags.optimize == 0
    prior = load(PRIOR["OUTPUT"].name)
    earlier = load(GROUP["OUTPUT"].name)
    prefix = prior["prefix"]
    root = REPLAY(prefix)
    assert len(prefix) == 41 and root[:4] == (CELL("d5"), F4, 1, (4, 5))
    for name, history in earlier["histories"].items():
        assert history == prefix + [name, "c5"]
    menu = ACTIONS(root)
    generate = sys.argv[1:] == ["--generate"]
    if not generate:
        assert not sys.argv[1:]
        saved = load(OUTPUT.name)
    remaining = set(prior["remaining_pairs"])
    proofs, covered = {}, {}
    failed = Counter()
    observations = 0
    for anchor, moves in REFERENCES.items():
        ref = ACTIONS(menu[anchor])["c5"]
        assert ref[:4] == (C5, F4, 1, (4, 4))
        ref_legal = ACTIONS(ref)
        for move in moves:
            id = f"{anchor}/{move}"
            proof = {} if generate else saved["reference_policies"][id]
            suggestions = earlier["policies"].get(anchor, {})
            branches, bound = compile_policy(ref, move, proof, generate, suggestions)
            proofs[id] = proof
            for key in sorted(remaining):
                pair = key.split("/")
                if anchor not in pair:
                    continue
                hidden = next(wall for wall in pair if wall != anchor)
                actual = ref_legal[hidden]
                assert actual[:4] == (C5, F4, 0, (4, 3))
                assert actual[4] == GRAPH["add_wall"](ref[4], hidden)
                if move not in ACTIONS(actual):
                    failed[(id, "initial action")] += 1
                    continue
                for reply, entry in branches.items():
                    if TRANSFER["compatible"](hidden, reply):
                        observations += 1
                        if not TRANSFER["supports_leaf"](entry, hidden):
                            failed[(id, reply)] += 1
                            break
                else:
                    covered[key] = {"policy": id, "deadline": 44 + bound}
                    remaining.remove(key)

    total = prior["total_covered_pairs"] + len(covered)
    assert total + len(remaining) == 3890
    result = {"prefix": prefix, "reference_policies": proofs, "new_pairs": covered,
              "remaining_pairs": sorted(remaining), "observations_checked": observations,
              "total_covered_pairs": total,
              "failed_tests": {f"{key}/{reply}": value for (key, reply), value in failed.items()}}
    if generate:
        OUTPUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert saved == result
    print("New wins", len(covered), "covered", total, "remaining", len(remaining))
    print("By policy", Counter(row["policy"] for row in covered.values()))
    print("New deadlines", Counter(row["deadline"] for row in covered.values()))
    print("Failure counts", failed)


if __name__ == "__main__":
    main()
