"""Check every legal two-wall b6 position in the one-spend pawn envelope."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
MODEL = run_path(str(HERE / "200-verify-ve3-pawn-first-one-spend.py"))
ACTIONS, REPLAY, CELL, NAME, RULES, load = (
    MODEL[key] for key in ("ACTIONS", "REPLAY", "CELL", "NAME", "RULES", "load")
)
OUT = HERE / "211-ve3-pair-coverage-check.json"
B5, B6 = map(CELL, ("b5", "b6"))


def compose():
    projection = load("209-ve3-all-spent-direct-check.json")
    history = projection["history"]
    board = REPLAY(history)[4]
    names = {NAME(sq): sq for sq in map(CELL, projection["layers"]["1"])}
    old = load("196-ve3-other-entrance-continuations-check.json")
    old["Hf4"] = load("195-ve3-hf4-continuation-check.json")
    assert all(old[wall]["history"] == history + [wall] for wall in old)
    records = {wall: data["policies"] for wall, data in old.items()}
    sample = load("198-ve3-two-entrance-finishes-check.json")
    records.update({wall: data["normal"]["live"]["policies"] for wall, data in sample.items()})
    second = load("206-ve3-second-wall-replies-check.json")
    special = load("207-ve3-ha7-c6-transfer-check.json")
    comp = load("208-ve3-early-wall-composition-check.json")
    assert history == second["history"] == special["history"] == comp["history"]
    specific = {wall: set(data["policies"]) for wall, data in second["layouts"].items()}
    assert special["Vb6_b3_Ha7_deadline"] is not None
    specific["Vb6"].add("b3/Ha7")
    assert all(type(value) is str for value in special["branches"].values())
    specific["Ha7"].update(special["branches"])

    counts = Counter()
    gaps = {}
    parsed = {o + NAME((x, y)): after for (o, x, y), after in RULES["wall_layouts"](board)}
    for first, first_layout in sorted(parsed.items()):
        for (o, x, y), pair in RULES["wall_layouts"](first_layout):
            second = o + NAME((x, y))
            if first >= second:
                continue
            assert second in parsed
            if B6 not in RULES["goal_component"](pair, 9):
                continue
            b_goals = RULES["goal_component"](pair, 1)
            for name, square in names.items():
                if square not in b_goals:
                    continue
                counts["legal_positions"] += 1
                for prior, later in ((first, second), (second, first)):
                    plan = records.get(prior, {}).get(name)
                    if plan is not None:
                        assert plan["action"] == "b6"
                        assert later in plan["replies"]
                        assert B6 in RULES["movable"](B5, square, RULES["closed"](parsed[prior]))
                        assert B5 in RULES["goal_component"](parsed[prior], 9)
                        assert square in RULES["goal_component"](parsed[prior], 1)
                        counts["one_wall_reference_children"] += 1
                        break
                    if name + "/" + later in specific.get(prior, ()):
                        counts["exact_second_wall_children"] += 1
                        break
                else:
                    gaps.setdefault(first + "/" + second, []).append(name)
    counts["open_positions"] = sum(map(len, gaps.values()))
    counts["open_layouts"] = len(gaps)
    return {"history": history, "wall_policy_domains": sorted(records),
            "counts": dict(counts), "gaps": gaps}


def main():
    assert sys.flags.optimize == 0
    result = compose()
    if sys.argv[1:] == ["--record"]:
        OUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert not sys.argv[1:] and load(OUT.name) == result
    print(result["counts"])


if __name__ == "__main__":
    main()
