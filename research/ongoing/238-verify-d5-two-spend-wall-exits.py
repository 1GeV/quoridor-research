"""Enumerate exact third-wall children and apply the c5 retreat theorem."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
MODEL = run_path(str(HERE / "219-verify-d5-two-spend-pawn-transfer.py"))
BITS = run_path(str(HERE / "slice-bit-route-components.py"))
GRAPH, RULES, CELL, NAME, REPLAY, load = (
    MODEL[key] for key in ("GRAPH", "RULES", "CELL", "NAME", "REPLAY", "load")
)
OUT = HERE / "238-d5-two-spend-wall-exits-check.json"


def compose():
    source = load("219-d5-two-spend-pawn-transfer-check.json")
    retreat = load("234-d5-two-spend-retreat-check.json")
    extra = load("237-d5-i8-three-spend-complete-check.json")
    history = source["history"]
    assert history == retreat["history"] == extra["history"]
    assert retreat["last_wall_deadline"] == 81 and extra["all_covered"]
    reference = REPLAY(history + ["g5", "Vd3"])[4]
    slots = {o + NAME((x, y)): (o, x, y) for (o, x, y), _ in RULES["wall_layouts"](reference)}
    edges = {name: RULES["rules"]["EDGES"][slot] for name, slot in slots.items()}
    components = BITS["make_components"](RULES["closed"](reference), edges)
    bit = lambda sq: 1 << BITS["square_index"](CELL(sq))
    compatible = {w: {label for label in slots if label != w
                      and RULES["compatible"](slots[label], (slots[w],))}
                  for w in slots}
    c5 = CELL("c5")
    counts = Counter()
    residual = set()
    covered = set()
    blocked = Counter()
    for key, row in source["pawn_reply_covers"].items():
        first, second, b = key.split("/")
        action = row["action"]
        if action == "Ha8":
            a = "c5"
            prev = tuple(sorted((first, second, "Ha8")))
            assert "Vb5" in prev
            edge = None
        else:
            a = action
            prev = (first, second)
            edge = GRAPH["EDGE"](CELL(a), c5)
            assert not any(edge in edges[name] for name in prev)
            assert edge not in RULES["closed"](reference)
        candidates = set.intersection(*(compatible[name] for name in prev))
        for reply in candidates:
            after = tuple(sorted((*prev, reply)))
            up, down = components(after)
            if not (up & bit(a) and down & bit(b)):
                continue
            counts["ordered_" + action] += 1
            child = "/".join((action, b, *after))
            if edge is not None and edge not in edges[reply]:
                assert up & bit("c5")
                covered.add(child)
            else:
                residual.add(child)
                blocked[action + "/" + reply] += 1
    assert not (covered & residual)
    counts["retreat_children"] = len(covered)
    counts["exact_residual_children"] = len(residual)
    counts["exact_children"] = len(covered) + len(residual)
    return {"history": history, "counts": dict(counts),
            "retreat_deadline": 87, "residual": sorted(residual),
            "blocked_orders": dict(sorted(blocked.items()))}


def main():
    assert sys.flags.optimize == 0
    result = compose()
    if sys.argv[1:] == ["--record"]:
        OUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert not sys.argv[1:] and load(OUT.name) == result
    print(result["counts"])
    print("Residual by A action", dict(Counter(key.split("/")[0] for key in result["residual"])))
    print("Retreat blockers", {k: v for k, v in result["blocked_orders"].items()
                                if not k.startswith("Ha8/")})


if __name__ == "__main__":
    main()
