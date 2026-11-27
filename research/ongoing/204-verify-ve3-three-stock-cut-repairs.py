"""Try a specific continuation for the stock-three Ha7 and b5 holes."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
BASE = run_path(str(HERE / "203-verify-ve3-three-stock-b6.py"))
ACTIONS, CELL, LEAVES, REPLAY, load = (
    BASE[key] for key in ("ACTIONS", "CELL", "LEAVES", "REPLAY", "load")
)
OUT = HERE / "204-ve3-three-stock-cut-repairs-check.json"


def cover_first(state, action, discovery):
    actions = LEAVES["fast_actions"](state)
    if action not in actions:
        return None, []
    menu = LEAVES["fast_actions"](actions[action])
    repairs, unresolved = {}, []
    for reply, child in sorted(menu.items()):
        policy = discovery.leaf(child) if isinstance(child, tuple) else None
        if policy is None:
            unresolved.append(reply)
        else:
            repairs[reply] = policy
    if not unresolved:
        return {"action": action, "replies": repairs}, []
    for reply in unresolved:
        child = menu[reply]
        policy = discovery.cover(child, 1, 6) if isinstance(child, tuple) else None
        if policy is None:
            return None, unresolved
        repairs[reply] = policy
    return {"action": action, "replies": repairs}, unresolved


def verify(saved=None):
    audit = load(BASE["OUT"].name)
    history = audit["history"]
    reference = REPLAY(history)[4]
    fixtures = {}
    for square, case in sorted(audit["cases"].items()):
        first = (CELL("b5"), CELL(square), 0, (3, 3), reference)
        menu = ACTIONS(ACTIONS(first)["b6"])
        for reply in case["open"]:
            fixtures[square + "/" + reply] = menu[reply]
    proof = {} if saved is None else saved["policies"]
    screens = {} if saved is None else saved["screens"]
    if saved is None:
        discovery = LEAVES["Adaptive"](20, 330000, 23000)
        try:
            for key, state in sorted(fixtures.items()):
                action = "c6" if key.endswith("/Ha7") else "b7"
                policy, tested_holes = cover_first(state, action, discovery)
                screens[key] = tested_holes
                if policy is not None:
                    proof[key] = policy
        except LEAVES["BudgetReached"]:
            pass
    counts = Counter()
    assert proof.keys() <= fixtures.keys()
    deadlines = {key: 62 + LEAVES["PREVIOUS"]["check"](fixtures[key], policy, counts)
                 for key, policy in sorted(proof.items())}
    complete = {}
    for name, row in audit["cases"].items():
        if all(name + "/" + reply in deadlines for reply in row["open"]):
            bounds = {**audit["transferred"], **audit["new_deadlines"], **deadlines}
            complete[name] = max(t for key, t in bounds.items() if key.startswith(name + "/"))
    return {"history": history, "screens": screens, "policies": proof, "deadlines": deadlines,
            "unresolved": sorted(fixtures.keys() - proof.keys()), "complete": complete, "counts": dict(counts)}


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
    print("Complete squares", result["complete"])
    print("Missing cut repairs", result["unresolved"])
    print("Capped screen holes", result["screens"])


if __name__ == "__main__":
    main()
