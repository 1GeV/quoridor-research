"""Verify the Vb4 and Vb5 repairs for the i8 arrival."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
FAR = run_path(str(HERE / "216-verify-d5-c5-i8-one-spend.py"))
ENGINE, REPLAY, CELL, load = (FAR[k] for k in ("ENGINE", "REPLAY", "CELL", "load"))
ACTIONS, GRAPH = ENGINE["ACTIONS"], ENGINE["GRAPH"]
OUT = HERE / "218-d5-i8-vertical-repairs-check.json"


def route(state, pair, engine):
    if pair is not None:
        attempt = {"finish": pair}
        try:
            ENGINE["PREVIOUS"]["check"](state, attempt, Counter())
        except AssertionError:
            pass
        else:
            return attempt
    return engine.leaf(state)


def pawn_or_wall(label):
    return label if label[0] in "HV" else "pawn"


def construct(state, wall, engine):
    if wall == "Vb4":
        data = load("111-seam-vb4-win-check.json")
        action = data["A_first"]
        first = {}
        for label, child in sorted(ACTIONS(ACTIONS(state)[action]).items()):
            assert isinstance(child, tuple)
            pattern = data["policy"].get(pawn_or_wall(label))
            assert pattern is not None, label
            steer = pattern["A_second"]
            node = ACTIONS(child).get(steer)
            assert node is not None, (label, steer)
            branches = {}
            for reply, after in sorted(ACTIONS(node).items()):
                assert isinstance(after, tuple)
                pair = pattern["B_second_observations"].get(pawn_or_wall(reply))
                proof = route(after, pair, engine)
                assert proof is not None, (label, steer, reply)
                branches[reply] = proof
            first[label] = {"action": steer, "replies": branches}
        return {"action": action, "replies": first}

    data = load("110-seam-vb5-west-detour-check.json")
    action = data["A_first"]
    first = {}
    for label, child in sorted(ACTIONS(ACTIONS(state)[action]).items()):
        assert isinstance(child, tuple)
        pattern = data["first_replies"].get(pawn_or_wall(label))
        if label == "Hc5":
            steer = "Hb7"
            branches = {}
            for reply, after in sorted(ACTIONS(ACTIONS(child)[steer]).items()):
                assert isinstance(after, tuple)
                proof = route(after, [None, "c5 c4 b4 b5 b6 b7 a7 a8 b8 c8 c9"], engine)
                assert proof is not None, (label, steer, reply)
                branches[reply] = proof
            first[label] = {"action": steer, "replies": branches}
        else:
            preferred = [pattern["A_wall"], pattern["route"]] if pattern is not None else None
            proof = route(child, preferred, engine)
            assert proof is not None, label
            first[label] = proof
    return {"action": action, "replies": first}


def main():
    assert sys.flags.optimize == 0
    record = sys.argv[1:] == ["--record"]
    assert record or not sys.argv[1:]
    previous = load("217-d5-i8-policy-transfer-check.json")
    assert previous["open"] == ["Vb4", "Vb5"]
    board = REPLAY(previous["history"] + ["g5", "Vd3"])[4]
    plans = {} if record else load(OUT.name)["policies"]
    counts = Counter()
    bounds = {}
    engine = ENGINE["Adaptive"](26, 345000, 16500)
    for wall in previous["open"]:
        state = (CELL("c5"), CELL("i8"), 0, (3, 3), GRAPH["add_wall"](board, wall))
        if record:
            try:
                plans[wall] = construct(state, wall, engine)
            except (ENGINE["BudgetReached"], AssertionError, KeyError) as error:
                print("Open", wall, error, flush=True)
        if wall in plans:
            bounds[wall] = 54 + ENGINE["PREVIOUS"]["check"](state, plans[wall], counts)
    result = {"history": previous["history"], "policies": plans, "bounds": bounds,
              "covered": len(previous["policies"]) + len(plans), "counts": dict(counts)}
    if record:
        OUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert result == load(OUT.name)
    print("One-spend i8 layouts covered", result["covered"], "/ 80", bounds)


if __name__ == "__main__":
    main()
