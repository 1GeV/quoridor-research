"""Transfer stock-three b6 children to the direct one-spend arrivals."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
SCAN = run_path(str(HERE / "200-verify-ve3-pawn-first-one-spend.py"))
ACTIONS, REPLAY, CELL, NAME, RULES, load = (
    SCAN[k] for k in ("ACTIONS", "REPLAY", "CELL", "NAME", "RULES", "load")
)
OUT = HERE / "205-ve3-one-spend-b6-transfers-check.json"
B5, B6 = map(CELL, ("b5", "b6"))


def verify():
    source = load(SCAN["OUT"].name)
    zero = load("203-ve3-three-stock-b6-audit.json")
    repair = load("204-ve3-three-stock-cut-repairs-check.json")
    assert source["history"] == zero["history"] == repair["history"]
    root = REPLAY(source["history"])
    reference = root[4]
    deadlines = {**zero["transferred"], **zero["new_deadlines"], **repair["deadlines"]}
    assert set(repair["complete"]) == set(zero["cases"])
    legal_layouts = {o + NAME((x, y)): placed for (o, x, y), placed in RULES["wall_layouts"](reference)}
    known = {}
    for square in sorted(zero["cases"]):
        q = CELL(square)
        first = (B5, q, 0, (3, 3), reference)
        after = ACTIONS(first)["b6"]
        for reply, child in ACTIONS(after).items():
            if reply[0] in "HV":
                assert child == (B6, q, 0, (3, 2), legal_layouts[reply])
                key = square + "/" + reply
                known[child] = deadlines[key]

    results = {}
    notes = Counter()
    for first, frontier in source["arrival_data"].items():
        for wall, row in frontier["direct_one_spend"].items():
            layout = legal_layouts[wall]
            closed = RULES["closed"](layout)
            for square in row["open"]:
                q = CELL(square)
                key = "/".join((first, wall, square))
                state = (B5, q, 0, (3, 2), layout)
                if B6 not in RULES["movable"](B5, q, closed):
                    notes["first_move_blocked"] += 1
                    results[key] = {"b6_legal": False}
                    continue
                a_child = (B6, q, 1, (3, 2), layout)
                pawn_replies = set(RULES["movable"](a_child[1], a_child[0], closed))
                assert pawn_replies
                found, missing = {}, []
                for dest in sorted(pawn_replies):
                    child = (B6, dest, 0, (3, 2), layout)
                    if dest[1] > 1 and child in known:
                        found[NAME(dest)] = known[child]
                    else:
                        missing.append(NAME(dest))
                notes["matching_pawn_replies"] += len(found)
                notes["missing_pawn_replies"] += len(missing)
                notes["all_pawn_replies_match"] += not missing
                results[key] = {"b6_legal": True, "matched": found, "missing": sorted(missing)}
    return {"history": source["history"], "one_spend_start_count": len(results),
            "totals": dict(notes), "cases": results}


def main():
    assert sys.flags.optimize == 0
    result = verify()
    if sys.argv[1:] == ["--record"]:
        OUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert not sys.argv[1:] and load(OUT.name) == result
    print("One-spend starts", result["one_spend_start_count"], result["totals"])


if __name__ == "__main__":
    main()
