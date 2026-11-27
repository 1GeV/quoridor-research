"""Compose the widened zero-stock e5 entrance on the two-wall frontier."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys
from time import perf_counter

HERE = Path(__file__).resolve().parent
SPENT = run_path(str(HERE / "188-verify-d6-adjacent-spent-entry.py"))
LAST = SPENT["FIXTURES"]
load, CELL = SPENT["load"], SPENT["CELL"]
OUT = HERE / "189-d6-two-wall-entrance-composition-check.json"
CAPS = (5, 7, 11, 17, 23, 29)


def main():
    assert sys.flags.optimize == 0
    problem, states = LAST["fixture_data"]()
    adjacent = load(SPENT["OUT"].name)
    prior = load(LAST["OUT"].name)
    region = load(SPENT["REGION"]["OUT"].name)
    assert adjacent["history"] == prior["history"] == problem["history"]
    assert set(adjacent["covered_layouts"]) == states.keys() and not adjacent["uncovered_layouts"]
    starts = set(map(CELL, region["e5_B_start_region"])) | set(map(CELL, adjacent["projection"]))
    assert len(starts) == 32
    b5 = set(map(CELL, region["b5_A_turn_superset"]))
    generate = sys.argv[1:] == ["--generate"]
    assert generate or not sys.argv[1:]
    ranks = {} if generate else load(OUT.name)["ranks"]
    total_time = perf_counter() + 40
    nodes = 0
    for key, state in sorted(states.items()):
        if not generate and key not in ranks:
            continue
        if generate and perf_counter() >= total_time:
            break
        verifier, counter = LAST["bounded_rank"](state[4], starts, b5,
            min(total_time, perf_counter() + 2) if generate else None)
        if generate:
            try:
                for horizon in CAPS:
                    if verifier(*state[:3], horizon):
                        ranks[key] = horizon
                        break
            except LAST["BudgetExceeded"]:
                pass
        else:
            assert ranks[key] in CAPS and verifier(*state[:3], ranks[key])
        nodes += counter["visits"]
    open_cases = sorted(states.keys() - ranks.keys() - prior["ranks"].keys())
    tail = adjacent["deadline_relative_to_e5"]
    new_bounds = {key: 48 + horizon + tail for key, horizon in ranks.items()}
    for key, horizon in prior["ranks"].items():
        new_bounds[key] = min(new_bounds.get(key, 1000), 48 + horizon + 28)
    result = {"history": problem["history"], "ranks": ranks, "open": open_cases,
              "maximum_absolute_deadline": max(new_bounds.values()), "coverage": len(new_bounds)}
    if generate:
        OUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert load(OUT.name) == result
    print("Covered", len(new_bounds), "of", len(states), "layouts. Open", open_cases)
    print("Rank distribution", dict(Counter(ranks.values())), "visits", nodes,
          "deadline", result["maximum_absolute_deadline"])


if __name__ == "__main__":
    main()
