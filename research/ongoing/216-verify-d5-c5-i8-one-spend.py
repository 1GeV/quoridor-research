"""Cover the i8 endpoint in the one-spend c5 layer."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
ENGINE = run_path(str(HERE / "169-verify-d5-adaptive-residual.py"))
REPLAY = run_path(str(HERE / "86-verify-b7-policy.py"))["replay"]
CELL, NAME, RULES, load = (ENGINE[key] for key in ("CELL", "NAME", "RULES", "load"))
OUT = HERE / "216-d5-c5-i8-one-spend-check.json"


def front_move(state, action, engine):
    actions = ENGINE["fast_actions"](state)
    if action not in actions:
        return None
    children = ENGINE["fast_actions"](actions[action])
    proofs = {}
    for reply, child in sorted(children.items(), key=lambda item: (item[0][0] in "HV", item[0])):
        if not isinstance(child, tuple):
            return None
        policy = engine.leaf(child)
        if policy is None:
            policy = engine.cover(child, 1, 8)
        if policy is None:
            return None
        proofs[reply] = policy
    return {"action": action, "replies": proofs}


def verify(saved=None):
    frontier = load("215-d5-c5-pawn-approach-check.json")
    assert frontier["outside_f4_envelope"]["1"] == ["i8"]
    start = REPLAY(frontier["history"] + ["g5", "Vd3"])
    a, b = CELL("c5"), CELL("i8")
    fixtures = {}
    for (o, x, y), board in RULES["wall_layouts"](start[4]):
        if a not in RULES["goal_component"](board, 9) or b not in RULES["goal_component"](board, 1):
            continue
        label = o + NAME((x, y))
        fixtures[label] = (a, b, 0, (3, 3), board)
    plans = {} if saved is None else saved["policies"]
    if saved is None:
        engine = ENGINE["Adaptive"](35, 530000, 28000)
        try:
            for label, state in sorted(fixtures.items()):
                policy = engine.leaf(state)
                if policy is None:
                    for action in ("c6", "b5", "c4"):
                        policy = front_move(state, action, engine)
                        if policy is not None:
                            break
                if policy is not None:
                    plans[label] = policy
        except ENGINE["BudgetReached"]:
            pass
    counts = Counter()
    deadlines = {name: 54 + ENGINE["PREVIOUS"]["check"](fixtures[name], plan, counts)
                 for name, plan in sorted(plans.items())}
    return {"history": frontier["history"], "policies": plans, "deadlines": deadlines,
            "wall_layouts": len(fixtures), "open": sorted(fixtures.keys() - plans.keys()),
            "counts": dict(counts)}


def main():
    assert sys.flags.optimize == 0
    record = sys.argv[1:] == ["--record"]
    assert record or not sys.argv[1:]
    old = None if record else load(OUT.name)
    result = verify(old)
    if record:
        OUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert old == result
    print("Win policies", len(result["policies"]), "of", result["wall_layouts"],
          "latest", max(result["deadlines"].values(), default=None), "open", result["open"])


if __name__ == "__main__":
    main()
