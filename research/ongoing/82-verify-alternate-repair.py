"""Replay the H(b,7) exception with an alternative wall repair."""
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
V = run_path(str(HERE / "80-verify-roof-wall-repair.py"))
fixture = run_path(str(HERE / "frontier-roof-predecessor-cases.py"))
actions, identity, movable, closed, protects_suffix = (
    V[k] for k in ("actions", "identity", "movable", "closed", "protects_suffix")
)

if __name__ == "__main__":
    assert not sys.flags.optimize
    root = dict(actions(fixture["state"], identity))["Hb7"]
    after_step = dict(actions(root, identity))["c8"]
    replies = dict(actions(after_step, identity))
    assert "Hb8" in replies
    for label, child in replies.items():
        assert not isinstance(child, str)
        if label != "Hb8":
            a, b, turn, _, layout = child
            assert turn == 0 and any(p[1] == 9 for p in movable(a, b, closed(layout)))
    repairs = dict(actions(replies["Hb8"], identity))
    checked = ["Vc7", "Vc8"]
    for move in checked:
        assert protects_suffix(repairs[move])
    print(json.dumps({"entry": "Hb7", "firstMove": "c8", "allReplies": len(replies),
                      "cut": "Hb8", "repairs": checked, "bound": 9}, indent=2))

