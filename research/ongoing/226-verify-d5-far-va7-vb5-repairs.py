"""Close the Va7/Vb5 cut left open by the Va7 route tree."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
FAR = run_path(str(HERE / "216-verify-d5-c5-i8-one-spend.py"))
ENGINE, REPLAY, RULES, CELL, NAME, load = (
    FAR[key] for key in ("ENGINE", "REPLAY", "RULES", "CELL", "NAME", "load")
)
GRAPH = ENGINE["GRAPH"]
OUT = HERE / "226-d5-far-va7-vb5-repairs-check.json"


def verify(saved=None, start_labels=("g8", "h7", "i6")):
    core = load("225-d5-far-va7-route-tree-check.json")
    earlier = load("220-d5-two-spend-exceptions-check.json")
    assert core["history"] == earlier["history"] and core["open_cores"] == ["Vb5"]
    reference = REPLAY(core["history"] + ["g5", "Vd3"])[4]
    fixed = GRAPH["add_wall"](GRAPH["add_wall"](reference, "Va7"), "Vb5")
    a = CELL("c5")
    fixtures = {}
    for (o, x, y), trial in RULES["wall_layouts"](fixed):
        if a not in RULES["goal_component"](trial, 9):
            continue
        wall = o + NAME((x, y))
        for name in start_labels:
            b = CELL(name)
            if b in RULES["goal_component"](trial, 1):
                fixtures[wall + "/" + name] = (a, b, 0, (3, 1), trial)
    policies = {} if saved is None else saved["policies"]
    original = earlier["policies"]["Va7/Vb5/h8"]["finish"]
    assert original[0] == "Hc5"
    if saved is None:
        engine = ENGINE["Adaptive"](22, 350000, 17000)
        failed = []
        for key, state in sorted(fixtures.items()):
            proposed = {"finish": [None if key.startswith("Hc5/") else original[0], original[1]]}
            try:
                ENGINE["PREVIOUS"]["check"](state, proposed, Counter())
            except AssertionError:
                failed.append(key)
            else:
                policies[key] = proposed
        print("Transferred finish", len(policies), "of", len(fixtures), flush=True)
        try:
            for key in failed:
                proof = engine.cover(fixtures[key], 2, 8)
                if proof:
                    policies[key] = proof
        except ENGINE["BudgetReached"]:
            pass
    counts = Counter()
    deadlines = {key: 54 + ENGINE["PREVIOUS"]["check"](fixtures[key], policy, counts)
                 for key, policy in sorted(policies.items())}
    return {"history": core["history"], "policies": policies, "deadlines": deadlines,
            "fixture_count": len(fixtures), "open": sorted(fixtures.keys() - policies.keys()),
            "counts": dict(counts)}


def main():
    assert sys.flags.optimize == 0
    record = sys.argv[1:] == ["--record"]
    assert record or not sys.argv[1:]
    saved = None if record else load(OUT.name)
    result = verify(saved)
    if record:
        OUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert result == saved
    print("Certified", len(result["policies"]), "of", result["fixture_count"],
          "by", max(result["deadlines"].values(), default=None), "open", result["open"])


if __name__ == "__main__":
    main()
