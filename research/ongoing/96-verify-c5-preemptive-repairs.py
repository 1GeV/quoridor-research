"""Verify the two additional repair policies at the c5 position."""
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
SOURCE = run_path(str(HERE / "93-check-b6-left-bypasses.py"))
LOAD, REPLAY, ACTIONS, PLAN = (SOURCE[k] for k in ("LOAD", "REPLAY", "ACTIONS", "candidate_plan"))


def main():
    assert not sys.flags.optimize
    stage95 = LOAD("95-c5-bypass-check.json")
    root = REPLAY(stage95["history"])
    first_replies = ACTIONS(root)
    repaired = {}
    for first_wall, own_wall in (("Hd5", "Vb8"), ("Vb6", "Ha8")):
        state = ACTIONS(first_replies[first_wall])[own_wall]
        policies = {}
        for reply, child in ACTIONS(state).items():
            assert isinstance(child, tuple)
            plan = PLAN(child, 9)
            assert plan is not None, reply
            policies[reply] = plan
        assert len(policies) == 88
        repaired[first_wall] = {"repair": own_wall, "reply_policies": policies,
                               "bound_after_first_wall": 2 + max(p[0] for p in policies.values())}
    missing = set(stage95["uncovered_initial_replies"]) - repaired.keys()
    assert missing == {"Vb4", "Vb5"}
    result = {"history": stage95["history"], "verified_replies": len(first_replies) - len(missing),
              "all_replies": len(first_replies), "uncovered": sorted(missing), "new_policies": repaired}
    (HERE / "96-c5-preemptive-repair-check.json").write_text(json.dumps(result, indent=2) + "\n",
                                                             encoding="utf-8")
    print(result["verified_replies"], result["all_replies"], result["uncovered"])
    print({wall: p["bound_after_first_wall"] for wall, p in repaired.items()})


if __name__ == "__main__":
    main()
