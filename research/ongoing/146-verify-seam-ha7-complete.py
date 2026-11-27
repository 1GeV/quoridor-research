"""Verify the last three H(a,7) triples and their reachability."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
PRIOR = run_path(str(HERE / "145-verify-seam-ha7-contact-repairs.py"))
GUIDE, PROBE, GRAPH, RULES, CELL = (
    PRIOR[key] for key in ("GUIDE", "PROBE", "GRAPH", "RULES", "CELL")
)
load, B5 = PRIOR["load"], PRIOR["B5"]
REPLAY = GUIDE["PRIOR"]["TRANSFER"]["BASE"]["REPLAY"]
OUTPUT = HERE / "146-seam-ha7-complete-check.json"
CASES = {
    "Ha7/Ha8/Vb7": ("Ha8", "Vb7", "Ha1"),
    "Ha7/Va8/Vb7": ("Va8", "Vb7", "Ha1"),
    "Ha7/Vb8/Vd5": ("Vb8", "Vd5", "Ha8"),
}


def triple_key(pair, reply):
    return "/".join(sorted((*pair.split("/"), reply)))


def main():
    assert sys.flags.optimize == 0
    prior = load(PRIOR["OUTPUT"].name)
    policy_reference = load("112-seam-vb6-final-one-wall-check.json")
    prefix = prior["prefix"]
    assert prefix == policy_reference["prefix"]
    start = REPLAY(prefix)
    assert len(prefix) == 43 and start[:4] == (CELL("d5"), CELL("f4"), 1, (3, 4))
    closed = RULES["closed"](start[4])
    projection = {start[1]}
    for _ in range(4):
        projection = {q for p in projection for q in GRAPH["neighbors"](p, closed)}
    assert len(projection) == 15
    reference = policy_reference["response_to_Ha7"]["elsewhere"]["B_observations"]
    residual = prior["remaining_pairs"]
    assert CASES.keys() == prior["failed"].keys()
    assert {triple_key(pair, reply) for pair, pending in residual.items()
            for reply in pending if "Ha7" in (*pair.split("/"), reply)} == CASES.keys()
    proved = {}
    for key, (first, second, guard) in CASES.items():
        pair = "/".join(sorted((first, second)))
        assert "Ha7" in residual[pair] and triple_key(pair, "Ha7") == key
        history = prefix + ["e4", "d4", "f4", "d3", "e4", "c3", "f4", "c4",
                            first, "c5", second, "b5", "Ha7"]
        a, b, side, reserves, layout = REPLAY(history)
        assert len(history) == 56 and (a, b, side, reserves) == (B5, CELL("f4"), 0, (3, 1))
        defenders = projection & RULES["goal_component"](layout, 1)
        assert b in defenders and B5 in RULES["goal_component"](layout, 9)
        policy, failure = PRIOR["verify_guard"](layout, defenders, guard, reference)
        assert failure is None and policy is not None
        proved[key] = {"history": history, "projection_size": len(defenders), **policy}
    remaining = {}
    for pair, pending in residual.items():
        unresolved = [reply for reply in pending if triple_key(pair, reply) not in proved]
        if unresolved:
            remaining[pair] = unresolved
    new_pairs = sorted(residual.keys() - remaining.keys())
    remaining_triples = {triple_key(pair, reply)
                         for pair, pending in remaining.items() for reply in pending}
    assert len(remaining_triples) == prior["remaining_triples"] - len(proved)
    result = {"prefix": prefix, "proved": proved, "new_parent_pairs": new_pairs,
              "overall_two_wall_coverage": prior["overall_two_wall_coverage"] + len(new_pairs),
              "remaining_triples": len(remaining_triples), "remaining_pairs": remaining}
    if sys.argv[1:] == ["--record"]:
        OUTPUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert not sys.argv[1:]
        assert load(OUTPUT.name) == result
    print("All H(a,7) triples covered by Stages 143–146.")
    print("New deadlines", dict(Counter(value["deadline"] for value in proved.values())))
    print("New parent pairs", len(new_pairs), "coverage", result["overall_two_wall_coverage"],
          "remaining triples", len(remaining_triples))


if __name__ == "__main__":
    main()
