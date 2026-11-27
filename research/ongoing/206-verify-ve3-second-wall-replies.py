"""Check the second-wall replies after b6 in the difficult first-wall layouts."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
FINISH = run_path(str(HERE / "195-verify-ve3-hf4-continuation.py"))
ACTIONS, REPLAY, GRAPH, CELL, load = (
    FINISH[key] for key in ("ACTIONS", "REPLAY", "GRAPH", "CELL", "load")
)
LEAVES = FINISH["LEAVES"]
OUT = HERE / "206-ve3-second-wall-replies-check.json"
PRIORITIES = ("Ha7", "Vb5", "Vb6")


def verify(first_wall, projection, saved):
    base = REPLAY(projection["history"])[4]
    layout = GRAPH["add_wall"](base, first_wall)
    q_labels = {key.split("/")[2] for key in projection["cases"] if key.split("/")[1] == first_wall}
    assert q_labels
    tasks = {}
    for q in sorted(q_labels):
        state = (CELL("b5"), CELL(q), 0, (3, 2), layout)
        replies = ACTIONS(ACTIONS(state)["b6"])
        for reply, child in replies.items():
            if reply[0] in "HV":
                assert child[:4] == (CELL("b6"), CELL(q), 0, (3, 1))
                tasks[q + "/" + reply] = child
    plans = {} if saved is None else saved["policies"]
    if saved is None:
        search = LEAVES["Adaptive"](18, 320000, 19000)
        try:
            for key, state in sorted(tasks.items()):
                proof = search.leaf(state)
                if proof:
                    plans[key] = proof
            for key in sorted(tasks.keys() - plans.keys()):
                proof = search.cover(tasks[key], 1, 8)
                if proof:
                    plans[key] = proof
        except LEAVES["BudgetReached"]:
            pass
    assert plans.keys() <= tasks.keys()
    counts = Counter()
    latest = max((62 + LEAVES["PREVIOUS"]["check"](tasks[key], plans[key], counts)
                  for key in sorted(plans)), default=None)
    remaining = sorted(tasks.keys() - plans.keys())
    return {"task_count": len(tasks), "policies": plans, "latest": latest,
            "open": remaining, "full_squares": sorted(q_labels - {key.split("/")[0] for key in remaining}),
            "counts": dict(counts)}


def main():
    assert sys.flags.optimize == 0
    record = sys.argv[1:2] == ["--record"]
    assert record or not sys.argv[1:]
    frontier = load("205-ve3-one-spend-b6-transfers-check.json")
    saved = load(OUT.name) if OUT.exists() else {"history": frontier["history"], "layouts": {}}
    assert saved["history"] == frontier["history"]
    targets = sys.argv[2:] or (PRIORITIES if record else sorted(saved["layouts"]))
    for first_wall in targets:
        result = verify(first_wall, frontier, None if record else saved["layouts"][first_wall])
        if record:
            saved["layouts"][first_wall] = result
            OUT.write_text(json.dumps(saved, separators=(",", ":")) + "\n", encoding="utf-8")
        else:
            assert saved["layouts"][first_wall] == result
        print(first_wall, len(result["policies"]), "of", result["task_count"], "covered by",
              result["latest"], "full squares", result["full_squares"],
              "open replies", dict(Counter(key.split("/")[1] for key in result["open"])), flush=True)


if __name__ == "__main__":
    main()
