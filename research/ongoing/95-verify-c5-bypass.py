"""Verify the c6 bypass for H(a,7) in the c5 position."""
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
BASE = run_path(str(HERE / "93-check-b6-left-bypasses.py"))
LOAD, REPLAY, ACTIONS, PLAN = (BASE[k] for k in ("LOAD", "REPLAY", "ACTIONS", "candidate_plan"))


def main():
    assert not sys.flags.optimize
    transfer = LOAD("95-c5-b5-transfer-extra-check.json")
    history = transfer["history"] + ["Ha7", "c6"]
    root = REPLAY(history)
    branches = ACTIONS(root)
    checked = {}
    for reply, child in branches.items():
        assert isinstance(child, tuple)
        proof = PLAN(child, 9)
        assert proof is not None, reply
        checked[reply] = proof
    assert len(checked) == 91
    deadlines = [entry[1] if entry[0] == "stage94" else entry[0]
                 for entry in transfer["covered"].values()]
    complete = {
        "history": transfer["history"], "after_Ha7_and_c6": checked,
        "bound_after_Ha7": 2 + max(p[0] for p in checked.values()),
        "covered_initial_reply_count": len(transfer["covered"]) + 1,
        "uncovered_initial_replies": [x for x in transfer["unproved"] if x != "Ha7"],
    }
    complete["max_bound_after_covered_reply"] = max(*deadlines, complete["bound_after_Ha7"])
    (HERE / "95-c5-bypass-check.json").write_text(json.dumps(complete, indent=2) + "\n",
                                                     encoding="utf-8")
    print({key: value for key, value in complete.items() if key not in {"history", "after_Ha7_and_c6"}})


if __name__ == "__main__":
    main()
