"""Replay the earlier b5 patterns on the i8 arrival with one wall spent."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
FAR = run_path(str(HERE / "216-verify-d5-c5-i8-one-spend.py"))
ENGINE, REPLAY, CELL, NAME, RULES, load = (
    FAR[key] for key in ("ENGINE", "REPLAY", "CELL", "NAME", "RULES", "load")
)
OLD = run_path(str(HERE / "107-verify-seam-one-wall-transfer.py"))
OUT = HERE / "217-d5-i8-policy-transfer-check.json"


def transfer(state, pattern, search, counts):
    if pattern and pattern["kind"] == "route":
        proposed = {"finish": pattern["template"]}
        try:
            ENGINE["PREVIOUS"]["check"](state, proposed, Counter())
        except AssertionError:
            pass
        else:
            counts["inherited_route"] += 1
            return proposed
    if pattern and pattern["kind"] == "pawn split":
        target = "near" if state[1] in OLD["PARTITION_SQUARES"] else "far"
        return transfer(state, pattern["branches"].get(target), search, counts)
    if pattern and pattern["kind"] == "repair":
        action = "Vb8"
        move = ENGINE["fast_actions"](state).get(action)
        if move is not None:
            branches = {}
            for reply, child in ENGINE["fast_actions"](move).items():
                if isinstance(child, str):
                    break
                next_pattern = pattern["branches"].get(reply if reply[0] in "HV" else "pawn")
                proof = transfer(child, next_pattern, search, counts)
                if proof is None:
                    break
                branches[reply] = proof
            else:
                return {"action": action, "replies": branches}
    proposed = search.leaf(state)
    if proposed is not None:
        counts["new_leaf"] += 1
    return proposed


def try_policy(state, label, old, search, counts):
    action = "c6" if label in ("Vb4", "Vb5") else "b5"
    move = ENGINE["fast_actions"](state).get(action)
    if move is None:
        return None
    replies = {}
    for reply, child in sorted(ENGINE["fast_actions"](move).items()):
        if isinstance(child, str):
            return None
        pattern = old.get(reply if reply[0] in "HV" else "pawn")
        proof = transfer(child, pattern, search, counts)
        if proof is None and reply == "Ha7":
            for repair in ("Vb8", "Hc5", "c6", "b6", "Vb4"):
                proof = FAR["front_move"](child, repair, search)
                if proof is not None:
                    break
        if proof is None:
            return None
        replies[reply] = proof
    return {"action": action, "replies": replies}


def verify(saved=None):
    last = load("216-d5-c5-i8-one-spend-check.json")
    prior = load("107-seam-one-wall-transfer-check.json")
    base = REPLAY(last["history"] + ["g5", "Vd3"])[4]
    a, b = CELL("c5"), CELL("i8")
    fixtures = {o + NAME((x,y)): (a, b, 0, (3, 3), board)
                for (o, x, y), board in RULES["wall_layouts"](base)
                if a in RULES["goal_component"](board, 9) and b in RULES["goal_component"](board, 1)}
    assert len(fixtures) == last["wall_layouts"]
    selected = last["policies"] if saved is None else saved["policies"]
    if saved is None:
        counts = Counter()
        search = ENGINE["Adaptive"](35, 520000, 21500)
        try:
            for label in sorted(fixtures.keys() - selected.keys()):
                old = prior["layouts"].get(label, {}).get("branches", {})
                proof = try_policy(fixtures[label], label, old, search, counts)
                if proof is not None:
                    selected[label] = proof
        except ENGINE["BudgetReached"]:
            pass
        print(dict(counts), flush=True)
    counts = Counter()
    bounds = {label: 54 + ENGINE["PREVIOUS"]["check"](fixtures[label], proof, counts)
              for label, proof in sorted(selected.items())}
    return {"history": last["history"], "policies": selected, "deadlines": bounds,
            "open": sorted(fixtures.keys() - selected.keys()), "counts": dict(counts)}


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
    print("Complete", len(result["policies"]), "open", result["open"], "latest",
          max(result["deadlines"].values(), default=None))


if __name__ == "__main__":
    main()
