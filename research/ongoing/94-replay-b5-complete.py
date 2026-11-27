"""Complete the b5 certificate after the remaining H(a,7) reply."""
from collections import Counter
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
DIRECT = run_path(str(HERE / "94-replay-b5-direct-finishes.py"))
LOAD, REPLAY, ACTIONS = (DIRECT[k] for k in ("LOAD", "REPLAY", "ACTIONS"))
PLAN = DIRECT["BASE"]["candidate_plan"]


def main():
    assert not sys.flags.optimize
    replay = LOAD("94-b5-direct-finish-replay.json")
    root = REPLAY(replay["history"])
    legal = ACTIONS(root)
    assert legal.keys() - replay["covered"].keys() == {"Ha7"}
    repair = ACTIONS(legal["Ha7"])["Vb8"]
    branches = ACTIONS(repair)
    solution = {}
    for reply, child in branches.items():
        assert isinstance(child, tuple)
        proof = PLAN(child, 8)
        assert proof is not None, reply
        solution[reply] = proof
    assert len(solution) == 88
    defer_bound = 2 + max(plan[0] for plan in solution.values())
    result = {"history": replay["history"], "position": ["b5", "d4", "B"],
              "stocks": [4, 5], "B_replies": len(legal),
              "first_B_wall": "Ha7", "A_repair": "Vb8", "after_repair": solution,
              "repair_bound_from_A_turn": defer_bound,
              "bound_from_B_turn": 1 + max(defer_bound, replay["max_half_turns_after_reply"])}
    (HERE / "94-b5-complete-replay.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print({k: v for k, v in result.items() if k not in {"history", "after_repair"}})
    print("checked continuation bounds", dict(sorted(Counter(plan[0] for plan in solution.values()).items())))


if __name__ == "__main__":
    main()
