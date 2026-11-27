"""Check residual V(c,8) three-wall layouts using an explicit route menu."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
PRIOR = run_path(str(HERE / "146-verify-seam-ha7-complete.py"))
GUIDE, GRAPH, RULES, B5 = (PRIOR[key] for key in ("GUIDE", "GRAPH", "RULES", "B5"))
load, add = GUIDE["load"], GUIDE["add"]
OUTPUT = HERE / "147-seam-b5-route-menu-check.json"
WEST = "b5 b6 b7 a7 a8 a9"
ROUND_WEST = "b5 b6 b7 a7 a8 b8 c8 c9"
CENTER = "b5 b6 b7 c7 c8 c9"
C6_BYPASS = "b5 b6 c6 c7 c8 c9"
PLANS = (
    (None, WEST),
    ("Hb7", WEST),
    ("Hb8", WEST),
    (None, "b5 b6 b7 b8 c8 c9"),
    ("Hb7", ROUND_WEST),
    ("Ha8", ROUND_WEST),
    (None, CENTER),
    ("Vb8", CENTER),
    ("Hc5", CENTER),
    ("Ha7", CENTER),
    (None, C6_BYPASS),
    ("Hc5", C6_BYPASS),
    ("Ha7", C6_BYPASS),
    (None, "b5 b4 c4 c5 c6 c7 c8 c9"),
    (None, "b5 c5 c6 c7 c8 c9"),
    (None, GUIDE["DETOUR"]),
)


def read_positions(prior):
    prefix = prior["prefix"]
    start = PRIOR["REPLAY"](prefix)
    assert len(prefix) == 43
    closed = RULES["closed"](start[4])
    projection = {start[1]}
    for _ in range(4):
        projection = {q for p in projection for q in GRAPH["neighbors"](p, closed)}
    assert len(projection) == 15
    triples = {
        PRIOR["triple_key"](pair, reply)
        for pair, pending in prior["remaining_pairs"].items() for reply in pending
    }
    assert len(triples) == prior["remaining_triples"] == 963
    for key in sorted(triples):
        layout = start[4]
        for wall in key.split("/"):
            layout = add(layout, wall)
        defenders = projection & RULES["goal_component"](layout, 1)
        yield key, layout, defenders


def route_policy(layout, defenders):
    if B5 not in RULES["goal_component"](layout, 9) or not defenders:
        return {"legal_arrival": False}
    for wall, route in PLANS:
        try:
            bound = GUIDE["fixed_route"](layout, defenders, (wall, route), True)
        except AssertionError:
            continue
        return {"A_wall": wall, "route": route, "deadline": 56 + bound}
    return None


def main():
    assert sys.flags.optimize == 0
    prior = load(PRIOR["OUTPUT"].name)
    proved = {}
    for key, layout, defenders in read_positions(prior):
        result = route_policy(layout, defenders)
        if result is not None:
            proved[key] = result

    residual = {}
    previous = prior["remaining_pairs"]
    for pair, pending in previous.items():
        missing = [reply for reply in pending if PRIOR["triple_key"](pair, reply) not in proved]
        if missing:
            residual[pair] = missing
    new_pairs = sorted(previous.keys() - residual.keys())
    remaining_triples = {
        PRIOR["triple_key"](pair, reply)
        for pair, pending in residual.items() for reply in pending
    }
    assert len(remaining_triples) == prior["remaining_triples"] - len(proved)
    result = {
        "prefix": prior["prefix"],
        "proved": proved,
        "new_parent_pairs": new_pairs,
        "remaining_triples": len(remaining_triples),
        "overall_two_wall_coverage": prior["overall_two_wall_coverage"] + len(new_pairs),
        "remaining_pairs": residual,
    }
    if sys.argv[1:] == ["--record"]:
        OUTPUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert not sys.argv[1:]
        assert load(OUTPUT.name) == result
    deadlines = Counter(value.get("deadline") for value in proved.values())
    print("Covered groups", len(proved), "deadlines", deadlines)
    print("Closed pairs", len(new_pairs), "coverage", result["overall_two_wall_coverage"],
          "remaining triples", len(remaining_triples))


if __name__ == "__main__":
    main()
