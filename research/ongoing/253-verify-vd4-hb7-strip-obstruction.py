"""Check a reachable row-6 barrier and verify an exact A repair."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
ENTRY = run_path(str(HERE / "251-verify-vd4-sixth-rank-entry.py"))
TOOL = run_path(str(HERE / "169-verify-d5-adaptive-residual.py"))
ACTIONS, CELL, REPLAY, GRAPH, RULES, load = (
    ENTRY[key] for key in ("ACTIONS", "CELL", "REPLAY", "GRAPH", "RULES", "load")
)
NAME = ENTRY["ENTRY"]["NAME"]
OUT = HERE / "253-vd4-hb7-strip-obstruction-check.json"
SUFFIX = "Vd4 Hd5 Vb6 d4 g3 d3 g4 c3 g3 c4 g4 c5 g3 c6 g4".split()


def restricted_component(board, origin):
    closed = RULES["closed"](board)
    reached = {origin}
    queue = [origin]
    for point in queue:
        for step in GRAPH["neighbors"](point, closed) - reached:
            if step[1] >= 6:
                reached.add(step)
                queue.append(step)
    return reached


def verify(saved=None):
    previous = load("251-vd4-sixth-rank-entry-check.json")
    history = previous["history"] + SUFFIX
    assert len(history) == 56
    c6 = REPLAY(history)
    assert c6[:4] == (CELL("c6"), CELL("g4"), 0, (3, 2))
    assert set(ACTIONS((*c6[:3], (0, 0), c6[4]))) == {"c5", "c7"}
    before_cut = ACTIONS(c6)["c7"]
    start = ACTIONS(before_cut)["Hb7"]
    assert start[:4] == (CELL("c7"), CELL("g4"), 0, (3, 1))
    assert CELL("c7") in RULES["goal_component"](start[4], 9)
    assert CELL("g4") in RULES["goal_component"](start[4], 1)
    pocket = restricted_component(start[4], start[0])
    assert sorted(map(NAME, pocket)) == ["c6", "c7"]
    assert set(ACTIONS((*start[:3], (0, 0), start[4]))) == {"c6"}

    if saved is None:
        discovery = TOOL["Adaptive"](8, 80000, 8000)
        plan = discovery.cover(start, 2, 7)
    else:
        plan = saved["policy"]
    assert plan is not None and plan.get("action") == "Vb3"
    counts = Counter()
    depth = TOOL["PREVIOUS"]["check"](start, plan, counts)
    return {"history_before_c7": history, "blocking_suffix": ["c7", "Hb7"],
            "pocket": sorted(map(NAME, pocket)), "policy": plan,
            "checked": dict(counts), "A_win_by": 58 + depth}


def main():
    assert not sys.flags.optimize
    record = sys.argv[1:] == ["--record"]
    assert record or not sys.argv[1:]
    saved = None if record else load(OUT.name)
    report = verify(saved)
    if record:
        OUT.write_text(json.dumps(report, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert saved == report
    print("Strip pocket", report["pocket"], "and exact repair by half-turn",
          report["A_win_by"], report["checked"])


if __name__ == "__main__":
    main()
