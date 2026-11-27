"""Move the second wall across the c6 step in the early Ha7 family."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
BASE = run_path(str(HERE / "206-verify-ve3-second-wall-replies.py"))
ACTIONS, REPLAY, GRAPH, CELL, LEAVES, load = (
    BASE[key] for key in ("ACTIONS", "REPLAY", "GRAPH", "CELL", "LEAVES", "load")
)
CORRIDOR = BASE["FINISH"]["ZERO"]["PREVIOUS"]
RULES, NAME = CORRIDOR["RULES"], CORRIDOR["NAME"]
OUT = HERE / "207-ve3-ha7-c6-transfer-check.json"
B6, C6 = map(CELL, ("b6", "c6"))


def compose(saved=None):
    stock_three = load("204-ve3-three-stock-cut-repairs-check.json")
    earlier = load(BASE["OUT"].name)
    assert stock_three["history"] == earlier["history"]
    board = REPLAY(stock_three["history"])[4]
    ha7 = GRAPH["add_wall"](board, "Ha7")
    common = {}
    for key, plan in stock_three["policies"].items():
        if not key.endswith("/Ha7"):
            continue
        name, _ = key.split("/")
        assert plan["action"] == "c6"
        start = (B6, CELL(name), 0, (3, 2), ha7)
        menu = ACTIONS(ACTIONS(start)["c6"])
        assert menu.keys() == plan["replies"].keys()
        for reply, child in menu.items():
            if reply[0] in "HV":
                common[child] = plan["replies"][reply]

    vb6 = GRAPH["add_wall"](ha7, "Vb6")
    exceptional = (B6, CELL("b3"), 0, (3, 1), vb6)
    if saved is None:
        engine = LEAVES["Adaptive"](14, 260000, 16500)
        try:
            extra = engine.cover(exceptional, 3, 10)
        except LEAVES["BudgetReached"]:
            extra = None
    else:
        extra = saved["Vb6_b3_Ha7"]
    counts = Counter()
    extra_deadline = 62 + LEAVES["PREVIOUS"]["check"](exceptional, extra, counts) if extra else None

    span = set(map(CELL, earlier["layouts"]["Vb5"]["full_squares"]))
    assert span
    sprint = {} if saved is None else saved["stock_zero_routes"]
    spent_deadline = None
    if saved is None or sprint:
        try:
            spent_deadline = 64 + CORRIDOR["route_tree"](ha7, span, 2, sprint, saved is None, pivot=C6)
        except (RuntimeError, AssertionError):
            assert saved is None
            sprint = {}
    branches = {}
    for q in sorted(span):
        a_state = (B6, q, 1, (3, 2), ha7)
        for wall, child in ACTIONS(a_state).items():
            if wall[0] not in "HV":
                continue
            key = NAME(q) + "/" + wall
            if key in earlier["layouts"]["Ha7"]["policies"]:
                branches[key] = "stage206-direct"
                continue
            if wall in ("Vb5", "Vb6"):
                other = earlier["layouts"][wall]["policies"].get(NAME(q) + "/Ha7")
                if child == exceptional and extra:
                    branches[key] = "Vb6-b3-extra"
                elif other:
                    assert GRAPH["add_wall"](GRAPH["add_wall"](board, wall), "Ha7") == child[4]
                    LEAVES["PREVIOUS"]["check"](child, other, counts)
                    branches[key] = "wall-order-transfer"
                else:
                    branches[key] = {"blocked": "c6"}
                continue
            next_state = ACTIONS(child).get("c6")
            if next_state is None:
                branches[key] = {"blocked": "c6"}
                continue
            a, b, turn, stock, layout = next_state
            assert (a, b, turn, stock) == (C6, q, 1, (3, 1))
            moves = ACTIONS(next_state)
            missing = []
            for reply, after in moves.items():
                if reply[0] in "HV":
                    if spent_deadline is None:
                        missing.append(reply)
                    else:
                        assert after[:4] == (C6, q, 0, (3, 0))
                elif after in common:
                    counts["pawn_transfers"] += 1
                else:
                    missing.append(reply)
            branches[key] = {"c6_unmatched_replies": sorted(missing)} if missing else "complete-c6"

    totals = dict(Counter(result if isinstance(result, str) else
                          next(iter(result)) for result in branches.values()))
    return {"history": earlier["history"], "Vb6_b3_Ha7": extra,
            "Vb6_b3_Ha7_deadline": extra_deadline, "stock_zero_routes": sprint,
            "stock_zero_deadline": spent_deadline, "coverage": totals,
            "branches": branches, "counts": dict(counts)}


def main():
    assert sys.flags.optimize == 0
    record = sys.argv[1:] == ["--record"]
    assert record or not sys.argv[1:]
    saved = None if record else load(OUT.name)
    result = compose(saved)
    if record:
        OUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert saved == result
    print("Early Ha7 branches", result["coverage"], result["counts"])
    print("Vb6 b3 deadline", result["Vb6_b3_Ha7_deadline"], "spent tree deadline", result["stock_zero_deadline"])


if __name__ == "__main__":
    main()
