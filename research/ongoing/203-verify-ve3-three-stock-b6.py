"""Audit the b6 first move on the pawn-first, zero-spend direct arrivals."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
FINISH = run_path(str(HERE / "195-verify-ve3-hf4-continuation.py"))
ACTIONS, REPLAY, CELL, NAME, load = (
    FINISH[key] for key in ("ACTIONS", "REPLAY", "CELL", "NAME", "load")
)
LEAVES = FINISH["LEAVES"]
OUT = HERE / "203-ve3-three-stock-b6-audit.json"
BASELINE_WALL_CASES = run_path(str(HERE / "200-verify-ve3-pawn-first-one-spend.py"))[
    "BASELINE_WALL_CASES"]


def policy_sets(history):
    checked = load("196-ve3-other-entrance-continuations-check.json")
    checked["Hf4"] = load("195-ve3-hf4-continuation-check.json")
    assert all(proof["history"] == history + [wall] for wall, proof in checked.items())
    sources = {wall: data["policies"] for wall, data in checked.items()}
    cases = load("198-ve3-two-entrance-finishes-check.json")
    for wall in BASELINE_WALL_CASES:
        sources[wall] = cases[wall]["normal"]["live"]["policies"]
    sources["He4"].update(load("202-ve3-pawn-first-he4-check.json")["live"]["policies"])
    return sources


def verify(saved=None):
    prior = load("200-ve3-pawn-first-one-spend-check.json")
    history = prior["history"]
    root = REPLAY(history)
    board = root[4]
    first_menu = ACTIONS(root)
    squares = set().union(*(set(case["direct_zero_spend"])
                            for case in prior["arrival_data"].values()))
    sources = policy_sets(history)
    borrowed = {}
    for wall, policies in sources.items():
        layout = first_menu[wall][4]
        for name, previous in policies.items():
            q = CELL(name)
            assert previous["action"] == "b6"
            sample = (CELL("b5"), q, 0, (3, 2), layout)
            for reply, child in ACTIONS(ACTIONS(sample)["b6"]).items():
                if reply[0] not in "HV" and isinstance(child, tuple):
                    borrowed.setdefault(child, previous["replies"][reply])
    proofs = {} if saved is None else saved["policies"]
    transferred, cases, counts = {}, {}, Counter()
    targets = {}
    for name in sorted(squares):
        q = CELL(name)
        state = (CELL("b5"), q, 0, (3, 3), board)
        replies = ACTIONS(ACTIONS(state)["b6"])
        assert "B-wins" not in replies
        cases[name] = {"all_replies": len(replies), "open": []}
        for reply, child in sorted(replies.items()):
            previous = borrowed.get(child)
            if previous is None:
                targets[name + "/" + reply] = child
                continue
            transferred[name + "/" + reply] = 62 + LEAVES["PREVIOUS"]["check"](
                child, previous, counts)
    if saved is None:
        engine = LEAVES["Adaptive"](15, 220000, 17000)
        queue = sorted(targets, key=lambda key: (key.split("/")[1][0] in "HV", key))
        try:
            for key in queue:
                node = targets[key]
                plan = engine.leaf(node)
                if plan is not None:
                    proofs[key] = plan
        except LEAVES["BudgetReached"]:
            pass
    assert proofs.keys() <= targets.keys()
    direct = {key: 62 + LEAVES["PREVIOUS"]["check"](targets[key], plan, counts)
              for key, plan in sorted(proofs.items())}
    for key in sorted(targets.keys() - direct.keys()):
        name, reply = key.split("/")
        cases[name]["open"].append(reply)
    complete = {name: max(deadline for key, deadline in (transferred | direct).items()
                          if key.startswith(name + "/"))
                for name, data in cases.items() if not data["open"]}
    return {"history": history, "cases": cases, "transferred": transferred,
            "policies": proofs, "new_deadlines": direct, "complete": complete, "counts": dict(counts)}


def main():
    assert sys.flags.optimize == 0
    record = sys.argv[1:] == ["--record"]
    assert record or not sys.argv[1:]
    saved = None if record else load(OUT.name)
    result = verify(saved)
    if record:
        OUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert saved == result
    print("Covered", len(result["transferred"]), "by exact transfer and",
          len(result["new_deadlines"]), "by new route,",
          sum(len(data["open"]) for data in result["cases"].values()), "open")
    print("Fully covered stock-three squares", result["complete"])
    print("Distinct unresolved replies", Counter(reply for row in result["cases"].values()
                                                 for reply in row["open"]))


if __name__ == "__main__":
    main()
