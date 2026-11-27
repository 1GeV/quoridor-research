"""Compose the three exhaustive cases at the exact half-turn 44 position."""
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
LIVE = run_path(str(HERE / "191-verify-d6-one-wall-ranked-policies.py"))
FIXED, DIRECT, load = (LIVE[name] for name in ("FIXED", "DIRECT", "load"))
OUT = HERE / "192-d6-d5-east-composition-check.json"


def compose():
    frontier = DIRECT["positions"]()
    assert frontier == load(DIRECT["OUT"].name)
    fixed = load(FIXED["OUT"].name)
    live = load(LIVE["OUT"].name)
    assert frontier["history"] == fixed["history"] == live["history"]
    assert live["deadlines"]["Vd6"].keys() == {"g4"}
    latest = frontier["successful_deadline"]
    case_counts = {"ordinary_e5": sum(frontier["successful_pairs"].values()),
                   "one_wall_at_e6": 0, "zero_walls_at_e6": 0, "one_wall_at_d6": 1}
    assert frontier["first_ply_blockers"].keys() == {"Vd6"}
    latest = max(latest, live["deadlines"]["Vd6"]["g4"])
    used = set()
    for order in frontier["second_ply_blockers"]:
        first, second = order.split("/")
        first_wall = first[0] in "HV"
        second_wall = second[0] in "HV"
        if first_wall and second_wall:
            layout = "/".join(sorted((first, second)))
            latest = max(latest, fixed["actual_A_absolute_deadlines"][layout])
            used.add(layout)
            case_counts["zero_walls_at_e6"] += 1
        else:
            assert first_wall or second_wall
            wall, pawn = (first, second) if first_wall else (second, first)
            latest = max(latest, live["deadlines"][wall][pawn])
            case_counts["one_wall_at_e6"] += 1
    assert used == fixed["actual_A_absolute_deadlines"].keys()
    assert case_counts["one_wall_at_e6"] == 16 and case_counts["zero_walls_at_e6"] == 274
    assert latest % 2 == 1
    return {"history": frontier["history"], "stocks": [3, 2], "A_turn": True,
            "root_play": "d6", "immediate_B_replies": frontier["root_reply_count"],
            "covered_paths": case_counts, "latest_finish": latest,
            "remaining_half_turns": latest - len(frontier["history"])}


def main():
    assert sys.flags.optimize == 0
    result = compose()
    if sys.argv[1:] == ["--record"]:
        OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    else:
        assert not sys.argv[1:] and load(OUT.name) == result
    print("All", result["immediate_B_replies"], "B replies covered", result["covered_paths"],
          "and A wins by half-turn", result["latest_finish"])


if __name__ == "__main__":
    main()
