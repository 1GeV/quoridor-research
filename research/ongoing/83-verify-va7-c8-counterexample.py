"""Replay the Va7 line and check why the fixed c8 detour does not apply."""
import json
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
FRONTIER = run_path(str(HERE / "frontier-verify.py"))
actions = FRONTIER["actions"]
identity = lambda *args: args

cases = json.loads((HERE / "frontier-roof-six-cases.json").read_text())
case = next(item for item in cases if item["name"] == "Va7")
state = (5, 1), (5, 9), 0, (10, 10), ()
for move in case["history"]:
    state = dict(actions(state, identity))[move]

assert state[:4] == ((4, 8), (8, 4), 0, (5, 6))
after_c8 = dict(actions(state, identity))["c8"]
assert after_c8[:4] == ((3, 8), (8, 4), 1, (5, 6))
after_hb8 = dict(actions(after_c8, identity))["Hb8"]
assert after_hb8[:4] == ((3, 8), (8, 4), 0, (5, 5))

responses = dict(actions(after_hb8, identity))
assert "Ha7" not in responses
after_b8 = responses["b8"]
assert after_b8[:4] == ((2, 8), (8, 4), 1, (5, 5))
assert "a8" not in dict(actions(after_b8, identity))

print(json.dumps({
    "replayedHistoryPlies": len(case["history"]),
    "line": ["Va7", "c8", "Hb8", "b8"],
    "stocksAfterHb8": list(after_hb8[3]),
    "Ha7LegalAfterHb8": "Ha7" in responses,
    "a8LegalAfterB8": "a8" in dict(actions(after_b8, identity)),
    "claim": "The Stage 80 repair and fixed c8-b8-a8-a9 suffix do not apply.",
}, indent=2))
