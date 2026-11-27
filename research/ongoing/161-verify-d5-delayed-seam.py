"""Verify every V(c,4) reply after a first wall and A c5."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
PRIOR = run_path(str(HERE / "160-verify-d5-wall-pawn-transposition.py"))
MENU = run_path(str(HERE / "158-verify-d5-b5-common-routes.py"))
RULES, CELL, NAME, REPLAY, load, ACTIONS = (
    PRIOR[key] for key in ("RULES", "CELL", "NAME", "REPLAY", "load", "ACTIONS")
)
GRAPH = MENU["GRAPH"]
OUTPUT = HERE / "161-d5-delayed-seam-check.json"
BLOCKERS = {"Hc3", "Hd3", "Hd4", "Vd4"}


def main():
    assert sys.flags.optimize == 0
    prior = load(PRIOR["OUTPUT"].name)
    approach = load("100-d5-seam-transfer-check.json")
    seam = approach["history_before_A_repair"] + ["Vd3"]
    base = REPLAY(seam)
    assert seam[:-2] == prior["history"] and len(seam) == 43
    assert base[:4] == (CELL("d5"), CELL("f4"), 1, (3, 4))
    closed = RULES["closed"](base[4])
    layers = [{base[1]}]
    for _ in range(6):
        layers.append({q for b in layers[-1] for q in GRAPH["neighbors"](b, closed)})
    assert base[1] in layers[4] & layers[6]
    assert layers[1] <= layers[5]
    earlier_two = load("148-seam-two-wall-complete-check.json")
    earlier_one = load("112-seam-vb6-final-one-wall-check.json")
    assert earlier_two["prefix"] == earlier_one["prefix"] == seam
    assert earlier_two["overall_two_wall_coverage"] == 3139
    assert earlier_two["latest_finish_for_two_early_wall_projection"] == 91
    first = ACTIONS(REPLAY(prior["history"]))
    generated = sys.argv[1:] == ["--generate"]
    if not generated:
        assert not sys.argv[1:]
        saved = load(OUTPUT.name)
    cases = {}
    coverage = Counter()
    blocking_policies = {}
    for label in sorted(prior["pawn_reply_histories"]):
        after_c5 = ACTIONS(first[label])["c5"]
        after_cut = ACTIONS(after_c5).get("Vc4")
        if after_cut is None:
            continue
        history = prior["history"] + [label, "c5", "Vc4"]
        assert after_cut[:4] == (CELL("c5"), CELL("f4"), 0, (4, 3))
        if label in BLOCKERS:
            assert "Vd3" not in ACTIONS(after_cut)
            if generated:
                policy, failure = MENU["build"]("Vc4", after_cut[4], {after_cut[1]})
                assert policy is not None and failure is None
            else:
                policy = saved["blocked_repair_policies"][label]["policy"]
            counts = Counter()
            bound = MENU["check"]("Vc4", after_cut[4], {after_cut[1]}, policy, counts)
            blocking_policies[label] = {"history": history, "policy": policy,
                                        "deadline": bound, "counts": dict(counts)}
            cases[label] = bound
            continue
        if label == "Vd3":
            assert after_cut[4] == base[4]
            assert after_cut[1] in layers[6]
            cases[label] = 71
            continue

        repaired = ACTIONS(after_cut)["Vd3"]
        assert repaired[:4] == (CELL("c5"), CELL("f4"), 1, (3, 3))
        reference = GRAPH["add_wall"](base[4], label)
        assert repaired[4] == reference
        for reply, state in ACTIONS(repaired).items():
            assert isinstance(state, tuple) and state[0] == CELL("c5") and state[2] == 0
            if reply[0] in "HV":
                assert state[1] in layers[4] and state[3] == (3, 2)
                assert state[4] == GRAPH["add_wall"](reference, reply)
                coverage["two_early_walls"] += 1
            else:
                assert state[1] in layers[5] and state[3:] == ((3, 3), reference)
                coverage["one_early_wall"] += 1
        cases[label] = 91
    assert blocking_policies.keys() == BLOCKERS
    assert len(cases) == 85
    result = {"prefix": prior["history"], "cases": cases,
              "blocked_repair_policies": blocking_policies,
              "stock_and_projection_matches": dict(coverage),
              "latest_finish": max(cases.values())}
    if generated:
        OUTPUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert saved == result
    print("All", len(cases), "delayed V(c,4) cuts verified by half-turn", max(cases.values()))
    print("Seam arrival matches", dict(coverage))
    print("Blocked repair deadlines", {name: cases[name] for name in sorted(BLOCKERS)})


if __name__ == "__main__":
    main()
