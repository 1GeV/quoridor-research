"""Transfer the one-early-wall contact projection to the verified b6 policies."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
COMPOSE = run_path(str(HERE / "178-verify-d6-hc3-corridor-composition.py"))
CONTACT = run_path(str(HERE / "180-verify-d6-contact-exit-projection.py"))
PARTIAL = run_path(str(HERE / "181-verify-d6-contact-b5-partial.py"))
REPLAY, ACTIONS, GRAPH, RULES, load, CELL, NAME = (
    COMPOSE[key] for key in ("REPLAY", "ACTIONS", "GRAPH", "RULES", "load", "CELL", "NAME")
)
OUT = HERE / "182-d6-contact-one-early-wall-check.json"


def run(generate):
    projected = load(CONTACT["OUT"].name)
    covered = load(PARTIAL["OUTPUT"].name)
    baseline = load(COMPOSE["ZERO"]["OUTPUT"].name)
    assert projected["history"] == covered["history"]
    root = REPLAY(projected["history"])
    assert root[:4] == (CELL("e5"), CELL("f5"), 1, (3, 2))
    reference = root[4]
    assert REPLAY(baseline["history"])[4] == reference
    b5, b6 = map(CELL, ("b5", "b6"))
    layer = {CELL(name) for key, row in projected["at_b5_A_turn"].items()
             if key.endswith("/1") for name in row}
    assert len(layer) == 39
    closed = RULES["closed"](reference)
    assert not layer & ({b5, b6} | GRAPH["neighbors"](b6, closed))
    GRAPH["check_cuts"](reference, GRAPH["path_edges"]((b5, b6)), b5, layer)
    destinations = {q for b in layer for q in GRAPH["neighbors"](b, closed)}
    all_proofs = {**baseline["policies"], **covered["new_zero_wall_policies"]}
    missing = destinations - set(map(CELL, all_proofs))
    assert sorted(map(NAME, missing)) == ["b4", "b5", "c4"]

    exact_matches = Counter()
    assert b6 in GRAPH["neighbors"](b5, closed)
    for (orientation, x, y), layout in RULES["wall_layouts"](reference):
        if b6 not in RULES["goal_component"](layout, 9):
            continue
        legal_defenders = RULES["goal_component"](layout, 1)
        label = orientation + NAME((x, y))
        assert layout == GRAPH["add_wall"](reference, label)
        for q in (destinations - missing) & legal_defenders:
            assert q not in {b5, b6}
            full_proof = all_proofs[NAME(q)]
            assert full_proof["action"] == "b6"
            assert label in full_proof["replies"]
            exact_matches[NAME(q)] += 1
    saved = None if generate else load(OUT.name)
    records = {} if generate else saved["last_wall_routes"]
    wall_finish = 66 + COMPOSE["all_double_wall_routes"](reference, layer, records, generate, rank_limit=21)
    return {"history": projected["history"], "projected_defender_squares": sorted(map(NAME, layer)),
            "pawn_destinations_with_proof": dict(exact_matches),
            "missing_pawn_destinations": sorted(map(NAME, missing)),
            "last_wall_routes": records, "last_wall_finish_by": wall_finish,
            "pawn_transfer_finish_by": covered["zero_wall_finish_by"]}


def main():
    assert sys.flags.optimize == 0
    generate = sys.argv[1:] == ["--generate"]
    assert generate or not sys.argv[1:]
    result = run(generate)
    if generate:
        OUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert load(OUT.name) == result
    print("One-early-wall arrivals: all last-wall replies covered by", result["last_wall_finish_by"])
    print("Pawn destinations covered", len(result["pawn_destinations_with_proof"]),
          "wall/square pairs", sum(result["pawn_destinations_with_proof"].values()))

if __name__ == "__main__":
    main()
