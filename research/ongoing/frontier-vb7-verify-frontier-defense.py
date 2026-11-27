"""Combine independently checked defenses after the first attacker action."""
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
CHECK = run_path(str(HERE / "frontier-vb7-tempo-verify.py"))
cell, actions, identity = (CHECK[key] for key in ("cell", "actions", "identity"))

if __name__ == "__main__":
    if sys.flags.optimize:
        raise RuntimeError("Run without Python optimization")
    horizon = int(sys.argv[1])
    case = next(row for row in json.loads((HERE / "frontier-roof-six-cases.json").read_text("utf-8-sig"))
                if row["name"] == "Vb7")
    root = (cell("e1"), cell("e9"), 0, (10, 10), ())
    for action in case["history"]:
        root = dict(actions(root, identity))[action]

    actual = dict(actions(root, identity))
    checked = {}
    expanded = grouped = 0
    for path in sys.argv[2:]:
        for report in json.loads(Path(path).read_text("utf-8-sig")):
            if report["status"] != "candidate":
                continue
            action, = report["suffix"]
            child = actual[action]
            if action in checked:
                continue
            rows, moves, walls = CHECK["verify_extra"](child, horizon - 1, report)
            checked[action] = rows
            expanded += moves
            grouped += walls
    print(json.dumps({"horizon": horizon, "states": sum(checked.values()),
                      "checkedAttackerStarts": len(checked),
                      "numberOfLegalStarts": len(actual),
                      "replayedTransitions": expanded, "groupedAttackerWalls": grouped,
                      "unresolved": sorted(actual.keys() - checked.keys())}, indent=2))
