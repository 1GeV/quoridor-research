"""Replay the b5 finishing cases on the widened e5/f5 corridor projection."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
EXITS = run_path(str(HERE / "180-verify-d6-contact-exit-projection.py"))
BASE = run_path(str(HERE / "177-verify-d6-hc3-zero-early-walls.py"))
OUTPUT = HERE / "181-d6-contact-b5-partial-check.json"
ACTIONS, CELL, REPLAY, load = (BASE[key] for key in ("ACTIONS", "CELL", "REPLAY", "load"))


def main():
    assert sys.flags.optimize == 0
    data = load(EXITS["OUT"].name)
    state = REPLAY(data["history"])
    assert state[:4] == (CELL("e5"), CELL("f5"), 1, (3, 2))
    b5 = CELL("b5")
    zero = load(BASE["OUTPUT"].name)
    assert REPLAY(zero["history"])[4] == state[4]
    generate = sys.argv[1:] == ["--generate"]
    assert generate or not sys.argv[1:]
    saved = None if generate else load(OUTPUT.name)
    additional = {} if generate else saved["new_zero_wall_policies"]
    zero_options = set.union(*(set(row) for key, row in data["at_b5_A_turn"].items() if key.endswith("/0")))
    two_options = set.union(*(set(row) for key, row in data["at_b5_A_turn"].items() if key.endswith("/2")))
    assert len(zero_options) == 39 and len(two_options) == 37
    known = zero_options & zero["policies"].keys()
    assert len(known) == 19
    if generate:
        discovery = BASE["LEAVES"]["Adaptive"](55, 430000, 14000)
        for key in sorted(zero_options - known - {"b4"}):
            arrival = (b5, CELL(key), 0, (3, 2), state[4])
            additional[key] = BASE["generate_policy"](arrival, discovery)
    assert set(additional) == zero_options - known - {"b4"}
    counts = Counter()
    verified = {}
    for key, policy in sorted(additional.items()):
        arrival = (b5, CELL(key), 0, (3, 2), state[4])
        verified[key] = 64 + BASE["LEAVES"]["PREVIOUS"]["check"](arrival, policy, counts)
    double_records = {} if generate else saved["zero_stock_route_tree"]
    bound_two = 64 + BASE["PREVIOUS"]["route_tree"](
        state[4], set(map(CELL, two_options)), 2, double_records, generate)
    result = {"history": data["history"], "transposed_zero_wall_squares": sorted(known),
              "new_zero_wall_policies": additional, "zero_wall_open": ["b4"],
              "zero_wall_finish_by": max(zero["deadline"], *verified.values()),
              "zero_stock_route_tree": double_records, "zero_stock_finish_by": bound_two,
              "counts": dict(counts)}
    if generate:
        OUTPUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert saved == result
    print("Zero early walls:", len(known) + len(verified), "of 39 defender squares by",
          result["zero_wall_finish_by"], "and all two-early-wall cases by", bound_two, dict(counts))


if __name__ == "__main__":
    main()
