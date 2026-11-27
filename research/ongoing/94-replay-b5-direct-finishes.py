"""Replay direct one-wall wins from the b5 predecessor."""
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
BASE = run_path(str(HERE / "93-check-b6-left-bypasses.py"))
RULES = BASE["RULES"]
LOAD = BASE["LOAD"]
REPLAY = BASE["REPLAY"]
ACTIONS = BASE["ACTIONS"]
ROUTE = RULES["route_plan"]

REPAIRS = {
    "Ha8": ("Hb7", "b5 b6 b7 a7 a8 b8 c8 c9"),
    "Hb7": ("Ha8", "b5 b6 b7 a7 a8 b8 c8 c9"),
    "Hb8": ("Hb7", "b5 b6 b7 a7 a8 a9"),
    "Va7": (None, "b5 b6 b7 b8 b9"),
    "Va8": ("Hb7", "b5 b6 b7 a7 a8 a9"),
}


def main():
    assert not sys.flags.optimize
    history = LOAD("93-b6-complete-check.json")["history"][:-2]
    a, b, turn, stocks, _ = root = REPLAY(history)
    assert [a, b, turn, stocks] == [(2, 5), (4, 4), 1, (4, 5)]
    policies = {}
    first_b = ACTIONS(root)
    for label, child in first_b.items():
        assert isinstance(child, tuple)
        if label == "Ha7":
            assert ROUTE(child, "b5 b6 b7 b8 b9", "Va7") is None
            continue
        wall, route = REPAIRS.get(label, ("Va7", "b5 b6 b7 b8 b9"))
        proof = ROUTE(child, route, wall)
        assert proof is not None, label
        policies[label] = proof
    assert len(first_b) == 95 and len(policies) == 94
    result = {"history": history, "legal_B_replies": len(first_b),
              "covered": policies, "open_replies": ["Ha7"],
              "max_half_turns_after_reply": max(p[0] for p in policies.values())}
    (HERE / "94-b5-direct-finish-replay.json").write_text(json.dumps(result, indent=2) + "\n",
                                                         encoding="utf-8")
    print("covered", len(policies), "max bound after reply", result["max_half_turns_after_reply"])


if __name__ == "__main__":
    main()
