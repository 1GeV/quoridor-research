"""Audit the direct entrance route and retain the exact blocking histories."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
REGION = run_path(str(HERE / "185-verify-d6-e5-entry-region.py"))
ACTIONS, CELL, REPLAY, load, RULES, GRAPH, NAME = (
    REGION[key] for key in ("ACTIONS", "CELL", "REPLAY", "load", "RULES", "GRAPH", "NAME")
)
OUT = HERE / "186-d6-e5-direct-frontier-check.json"


def ordinary(state, text):
    a, b, turn, stock, board = state
    assert turn == 0
    dest = CELL(text)
    if dest == b or dest not in GRAPH["neighbors"](a, RULES["closed"](board)):
        return None
    return dest, b, 1, stock, board


def positions():
    projection = load(REGION["OUT"].name)
    history = projection["first_east_layout_history"]
    root = REPLAY(history)
    assert root[:4] == (CELL("d5"), CELL("g4"), 0, (3, 2))
    reference = root[4]
    eligible = set(map(CELL, projection["e5_B_start_region"]))
    baseline = set(reference)
    failures, counts, partition, complete_first = {}, Counter(), Counter(), []
    first_failures = {}
    first_replies = ACTIONS(ACTIONS(root)["d6"])
    for first, after_first in sorted(first_replies.items()):
        e6 = ordinary(after_first, "e6")
        if e6 is None:
            first_failures[first] = history + ["d6", first]
            assert first == "Vd6"
            continue
        assert e6 == ACTIONS(after_first)["e6"]
        failed_here = False
        for second, after_second in sorted(ACTIONS(e6).items()):
            terminal = ordinary(after_second, "e5")
            if terminal is None:
                key = f"{first}/{second}"
                failures[key] = history + ["d6", first, "e6", second]
                assert "Hd5" in (first, second) or "He5" in (first, second)
                counts[after_second[3][1]] += 1
                failed_here = True
                continue
            a, b, turn, stock, board = terminal
            assert a == CELL("e5") and turn == 1 and stock[0] == 3
            assert baseline <= set(board) and stock[1] + len(board) - len(reference) == 2
            if b not in eligible:
                assert b == CELL("f5") and board == reference and stock == (3, 2)
                partition["exact_f5"] += 1
            else:
                partition["uniform_region"] += 1
        if not failed_here:
            complete_first.append(first)
    assert complete_first == ["Ve5"]
    assert sum(partition.values()) == 5294
    return {"history": history, "successful_pairs": dict(partition),
            "root_reply_count": len(first_replies), "full_first_replies": complete_first,
            "first_ply_blockers": first_failures, "second_ply_blockers": failures,
            "second_ply_blockers_by_B_stock": {str(stock): count for stock, count in counts.items()},
            "successful_deadline": 91}


def main():
    assert sys.flags.optimize == 0
    result = positions()
    if sys.argv[1:] == ["--record"]:
        OUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert not sys.argv[1:] and load(OUT.name) == result
    print("Direct route verified", result["successful_pairs"])
    print("Initial blockers", sorted(result["first_ply_blockers"]), "and later replies by stock",
          result["second_ply_blockers_by_B_stock"])


if __name__ == "__main__":
    main()
