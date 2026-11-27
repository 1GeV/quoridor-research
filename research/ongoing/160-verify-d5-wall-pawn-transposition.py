"""Verify every pawn reply after an earlier wall at the d5 predecessor."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
PRIOR = run_path(str(HERE / "159-verify-d5-pawn-menu-complete.py"))
GROUP = PRIOR["PRIOR"]
RULES, CELL, NAME, REPLAY, load, ACTIONS = (
    GROUP[key] for key in ("RULES", "CELL", "NAME", "REPLAY", "load", "ACTIONS")
)
OUTPUT = HERE / "160-d5-wall-pawn-transposition-check.json"


def main():
    assert sys.flags.optimize == 0
    pawn = load(PRIOR["OUTPUT"].name)
    e4 = load("98-c5-complete-check.json")
    seam = load("100-d5-seam-transfer-check.json")
    prefix = seam["history_before_A_repair"][:-1]
    root = REPLAY(prefix)
    assert len(prefix) == 41 and root[:4] == (CELL("d5"), CELL("f4"), 1, (4, 5))
    assert pawn["overall_deadline"] == len(e4["history"]) + e4["bound_from_B_turn"] == 61
    assert e4["history"] == prefix + ["e4", "c5"]
    earlier = {**pawn["histories"], "e4": e4["history"]}
    assert earlier.keys() == {"e4", "f3", "f5", "g4"}
    assert all(history == prefix + [q, "c5"] for q, history in earlier.items())
    virtual = {q: ACTIONS(REPLAY(history)) for q, history in earlier.items()}

    all_replies = ACTIONS(root)
    assert len(all_replies) == 95
    walls = {label: state for label, state in all_replies.items()
             if label[0] in "HV" and label != "Vc4"}
    assert len(walls) == 90
    after_pawn = {}
    second_wall_histories = Counter()
    for wall, position in walls.items():
        after_c5 = ACTIONS(position)["c5"]
        assert after_c5[:4] == (CELL("c5"), CELL("f4"), 1, (4, 4))
        moves = ACTIONS(after_c5)
        for destination in sorted(moves):
            if destination[0] in "HV":
                second_wall_histories[wall] += 1
                continue
            state = moves[destination]
            assert isinstance(state, tuple) and destination in earlier
            virtual_state = virtual[destination][wall]
            assert virtual_state == state
            assert state[:4] == (CELL("c5"), CELL(destination), 0, (4, 4))
            after_pawn.setdefault(wall, {})[destination] = prefix + [wall, "c5", destination]
    assert after_pawn.keys() == walls.keys()
    result = {"history": prefix, "first_wall_count": len(walls), "pawn_reply_histories": after_pawn,
              "wall_pawn_count": sum(map(len, after_pawn.values())),
              "wall_wall_count": sum(second_wall_histories.values()),
              "second_walls_by_first": dict(second_wall_histories), "latest_finish": 61}
    if sys.argv[1:] == ["--record"]:
        OUTPUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert not sys.argv[1:]
        assert load(OUTPUT.name) == result
    print("All", result["wall_pawn_count"], "wall/pawn pairs verified. Deadline 61.")
    print("The remaining two-wall sequences number", result["wall_wall_count"])


if __name__ == "__main__":
    main()
