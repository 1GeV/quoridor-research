"""Compare the three neighboring pawn approaches and verify the spent-four layer."""
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
SPENT = run_path(str(HERE / "150-verify-seam-four-early-walls.py"))
ACTIONS = run_path(str(HERE / "86-verify-b7-policy.py"))["actions"]
GRAPH, RULES, CELL, NAME, REPLAY, load = (
    SPENT[key] for key in ("GRAPH", "RULES", "CELL", "NAME", "REPLAY", "load")
)
OUT = HERE / "215-d5-c5-pawn-approach-check.json"


def verify(saved=None):
    earlier = load("174-d6-d5-first-seam-check.json")
    stock = load("100-d5-seam-transfer-check.json")
    route = tuple(map(CELL, earlier["approach"]))
    root = REPLAY(earlier["prefix"])
    menu = ACTIONS(root)
    reference = REPLAY(stock["history_before_A_repair"] + [stock["repair"]])[4]
    closed = RULES["closed"](reference)
    merged = {wall_count: set() for wall_count in range(5)}
    per_reply = {}
    baseline = None
    for reply in ("f4", "g3", "g5", "h4"):
        after = ACTIONS(menu[reply])["Vd3"]
        assert after[:4] == (CELL("d5"), CELL(reply), 1, (3, 4))
        assert after[4] == reference
        current = {0: {after[1]}}
        for step, at in enumerate(route):
            following = {}
            near = GRAPH["neighbors"](at, closed)
            viable = set.union(*current.values())
            assert not viable & (near | {at}) and all(q[1] != 1 for q in viable)
            if step < len(route) - 1:
                GRAPH["check_cuts"](reference, GRAPH["path_edges"](route[step:]), at, viable)
            for walls, squares in current.items():
                following.setdefault(walls, set()).update(
                    q for b in squares for q in GRAPH["neighbors"](b, closed))
                if walls < 4:
                    following.setdefault(walls + 1, set()).update(squares)
            assert all(q[1] != 1 for squares in following.values() for q in squares)
            if step < len(route) - 1:
                assert not any(route[step + 1] in squares for squares in following.values())
            current = following
        assert len(route) == 6 and set(current) == set(merged)
        if reply == "f4":
            baseline = current
        else:
            for k, squares in current.items():
                merged[k].update(squares)
        per_reply[reply] = {str(k): sorted(map(NAME, v)) for k, v in current.items()}
    assert baseline
    assert per_reply["f4"]["4"] == load(SPENT["OUTPUT"].name)["projection"]

    records = {} if saved is None else saved["four_spent_policy"]
    deadline = None
    if saved is None or records:
        try:
            deadline = SPENT["visit_tree"](reference, merged[4], saved is None, records)
        except (AssertionError, RuntimeError) as error:
            assert saved is None
            print("Spent-four verification gap", str(error), flush=True)
            records = {}
    return {"history": earlier["prefix"], "c5_A_turn_half_turn": 54, "defender_layers": per_reply,
            "outside_f4_envelope": {str(k): sorted(map(NAME, v - baseline[k])) for k, v in merged.items()},
            "four_spent_policy": records, "four_spent_deadline": deadline}


def main():
    assert sys.flags.optimize == 0
    record = sys.argv[1:] == ["--record"]
    assert record or not sys.argv[1:]
    stored = None if record else load(OUT.name)
    result = verify(stored)
    if record:
        OUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert stored == result
    print("New projection squares", result["outside_f4_envelope"])
    print("All-four-spent deadline", result["four_spent_deadline"], "nodes", len(result["four_spent_policy"]))


if __name__ == "__main__":
    main()
