"""Check the paired-wall scheduling transfer across the two-wall seam frontier."""
from collections import Counter
from itertools import combinations
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
TRANSFER = run_path(str(HERE / "107-verify-seam-one-wall-transfer.py"))
GRAPH, RULES, CELL, NAME = (TRANSFER[key] for key in ("GRAPH", "RULES", "CELL", "NAME"))
STAGE_107 = TRANSFER["OUT"]


def load(filename):
    return json.loads((HERE / filename).read_text(encoding="utf-8"))


def nearby(layout, square):
    return GRAPH["neighbors"](CELL(square), RULES["closed"](layout))


def transpose_b5(pair, earlier, exceptions):
    first, second = pair
    for incoming, late in ((first, second), (second, first)):
        if late in earlier[incoming].get("branches", {}):
            return incoming, late, 107
        if late == "Ha7" and incoming in exceptions:
            return incoming, late, exceptions[incoming]
    raise AssertionError(pair)


def main():
    assert not sys.flags.optimize
    earlier = load(STAGE_107.name)
    prefix = earlier["history_after_repair"]
    before = TRANSFER["BASE"]["REPLAY"](prefix)
    assert before[:4] == (CELL("d5"), CELL("f4"), 1, (3, 4))
    reference = before[4]
    closed = RULES["closed"](reference)
    layers = [{before[1]}]
    for _ in range(5):
        layers.append({dest for point in layers[-1] for dest in GRAPH["neighbors"](point, closed)})
    defenders = layers[4]
    assert len(defenders) == 15 and len(layers[5]) == 17
    for pivot in ("b5", "c6", "c5"):
        assert not defenders & (nearby(reference, pivot) | {CELL(pivot)})
    assert all(b[1] > 1 for b in layers[5])

    one_wall = {label: layout for label, layout, _ in TRANSFER["arrival_families"](prefix)}
    assert earlier["layouts"].keys() == one_wall.keys()
    covered_after_vb4 = load("111-seam-vb4-win-check.json")["policy"]
    covered_after_vb5 = load("110-seam-vb5-west-detour-check.json")["first_replies"]
    exceptions = {
        **dict.fromkeys(load("108-seam-three-one-wall-repairs-check.json")["repaired"], 108),
        "Hd5": 109,
        "Vb6": 112,
    }
    assert set(exceptions) == {"Hd5", "Hd7", "Vb6", "Vd5", "Vd6"}
    assert load("109-seam-hd5-contact-repair-check.json")["first_A_repair"] == "Vb8"
    assert load("112-seam-vb6-final-one-wall-check.json")["A_first"] == "b5"

    audit = []
    counts = Counter()
    for first, second in combinations(one_wall, 2):
        if not RULES["compatible"](GRAPH["WALL"](second), one_wall[first]):
            continue
        pair = tuple(sorted((first, second)))
        layout = GRAPH["add_wall"](one_wall[first], second)
        eligible = defenders & RULES["goal_component"](layout, 1)
        if CELL("c5") not in RULES["goal_component"](layout, 9) or not eligible:
            continue
        if "Ha7" in pair or "Hb8" in pair:
            method = "stage105"
            detail = None
        elif CELL("b5") in nearby(layout, "c5"):
            method = "b5"
            detail = transpose_b5(pair, earlier["layouts"], exceptions)
        elif "Vb4" in pair:
            other = next(wall for wall in pair if wall != "Vb4")
            if CELL("c6") in nearby(layout, "c5"):
                assert other in covered_after_vb4
                method = "c6"
                detail = (other, 111)
            else:
                method = "open"
                detail = "c6 unavailable"
        else:
            assert "Vb5" in pair
            other = next(wall for wall in pair if wall != "Vb5")
            slot = GRAPH["WALL"]("Ha8")
            if RULES["compatible"](slot, layout):
                guarded = GRAPH["add_wall"](layout, "Ha8")
                if (CELL("c5") in RULES["goal_component"](guarded, 9)
                        and eligible <= RULES["goal_component"](guarded, 1)):
                    assert other in covered_after_vb5
                    method = "Ha8"
                    detail = (other, 110)
                else:
                    method = "open"
                    detail = "Ha8 fails route test"
            else:
                method = "open"
                detail = "Ha8 conflicts"
        counts[method] += 1
        audit.append({"walls": pair, "first_A_start": method, "transfer": detail,
                      "possible_B_squares": len(eligible)})

    open_pairs = sorted(tuple(row["walls"]) for row in audit if row["first_A_start"] == "open")
    assert open_pairs == [("Ha8", "Vb5"), ("Hc5", "Vb4"), ("Va7", "Vb5"), ("Va8", "Vb5")]
    assert sum(counts.values()) == 3139 and counts["open"] == 4
    # Concrete standard-opening histories for all four excluded pairs.
    examples = {}
    for first, second in open_pairs:
        history = prefix + [first, "d4", "e4", "d3", "f4", "c3", "e4", "c4", "f4", "c5", second]
        arrival = TRANSFER["BASE"]["REPLAY"](history)
        assert arrival[:4] == (CELL("c5"), CELL("f4"), 0, (3, 2))
        examples[first + "/" + second] = history
    report = {"prefix": prefix, "counts": counts, "open_pairs": open_pairs,
              "open_histories": examples, "layout_audit": audit}
    (HERE / "113-seam-two-wall-pawn-transfer-check.json").write_text(
        json.dumps(report, separators=(",", ":")) + "\n", encoding="utf-8")
    print(json.dumps({"counts": counts, "outside_this_transfer": open_pairs}, indent=2))


if __name__ == "__main__":
    main()

