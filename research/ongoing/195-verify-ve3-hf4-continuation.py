"""Try and replay full-rule b5 continuations for the Hf4 entrance."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
COMPOSE = run_path(str(HERE / "178-verify-d6-hc3-corridor-composition.py"))
ZERO = COMPOSE["ZERO"]
LEAVES = ZERO["LEAVES"]
ACTIONS, REPLAY, GRAPH, RULES, load, CELL, NAME = (
    COMPOSE[key] for key in ("ACTIONS", "REPLAY", "GRAPH", "RULES", "load", "CELL", "NAME")
)
OUT = HERE / "195-ve3-hf4-continuation-check.json"
B5, B6 = map(CELL, ("b5", "b6"))


def verify(saved=None, reply="Hf4", seconds=45):
    source = load("194-ve3-b5-exit-check.json")
    case = source["cases"][reply]
    rows = case["B_squares_after_60"]
    reference = ACTIONS(REPLAY(source["history"]))[reply][4]
    result = two_wall_finish(reference, rows, 60, saved, seconds)
    return {"history": source["history"] + [reply], **result}


def two_wall_finish(reference, rows, at_b5, saved=None, seconds=45, generate_policy=None):
    zero_spent = set(map(CELL, rows["0"]))
    one_spent = set(map(CELL, rows["1"]))
    graph = RULES["closed"](reference)
    assert B6 in GRAPH["neighbors"](B5, graph)
    assert not one_spent & ({B5, B6} | GRAPH["neighbors"](B6, graph))
    GRAPH["check_cuts"](reference, GRAPH["path_edges"]((B5, B6)), B5, one_spent)
    pawn_targets = {q for b in one_spent for q in GRAPH["neighbors"](b, graph)}
    all_starts = zero_spent | pawn_targets

    proofs = {} if saved is None else saved["policies"]
    if saved is None:
        if generate_policy is None:
            generate_policy = ZERO["generate_policy"]
        discovery = LEAVES["Adaptive"](seconds, 420000, 14000)
        try:
            for b in sorted(all_starts, key=lambda b: (b not in zero_spent, b)):
                start = (B5, b, 0, (3, 2), reference)
                try:
                    proof = generate_policy(start, discovery)
                    if proof is not None:
                        proofs[NAME(b)] = proof
                except (AssertionError, KeyError) as err:
                    print("Unresolved projected square", NAME(b), str(err), flush=True)
        except LEAVES["BudgetReached"]:
            print("Search budget reached", flush=True)
    counts = Counter()
    deadlines = {}
    for square, proof in sorted(proofs.items()):
        b = CELL(square)
        assert b in all_starts
        start = (B5, b, 0, (3, 2), reference)
        assert proof["action"] == "b6"
        deadlines[square] = at_b5 + LEAVES["PREVIOUS"]["check"](start, proof, counts)

    transfers = 0
    for q in sorted(pawn_targets & set(map(CELL, proofs))):
        sample = (B5, q, 0, (3, 2), reference)
        for wall, child in ACTIONS(ACTIONS(sample)["b6"]).items():
            if wall[0] not in "HV":
                continue
            layout = GRAPH["add_wall"](reference, wall)
            assert child == (B6, q, 0, (3, 1), layout)
            assert wall in proofs[NAME(q)]["replies"]
            transfers += 1
    if saved is None or "last_wall_routes" in saved:
        records = {} if saved is None else saved["last_wall_routes"]
        try:
            wall_finish = at_b5 + 2 + COMPOSE["all_double_wall_routes"](
                reference, one_spent, records, saved is None, rank_limit=21)
        except (AssertionError, KeyError):
            assert saved is None
            extras = {}
        else:
            extras = {"last_wall_routes": records, "last_wall_finish_by": wall_finish}
    else:
        extras = {}

    return {"policies": proofs,
            "absolute_deadlines": deadlines, "counts": dict(counts), "pawn_transfers": transfers,
            "zero_spent_open": sorted(map(NAME, zero_spent - set(map(CELL, proofs)))),
            "one_spent_pawn_targets_open": sorted(map(NAME, pawn_targets - set(map(CELL, proofs)))),
            **extras}


def main():
    assert sys.flags.optimize == 0
    record = sys.argv[1:] == ["--record"]
    assert record or not sys.argv[1:]
    saved = None if record else load(OUT.name)
    result = verify(saved)
    if record:
        OUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert saved == result
    print("Verified policies", len(result["policies"]), "and transfers", result["pawn_transfers"])
    print("Unresolved projected squares", result["zero_spent_open"], result["one_spent_pawn_targets_open"])
    print("Last wall finish", result.get("last_wall_finish_by"), "policy deadline",
          max(result["absolute_deadlines"].values(), default=None))


if __name__ == "__main__":
    main()
