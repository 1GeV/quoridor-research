"""Compare both implementations on legal positions, including changed jump priority."""
from pathlib import Path
from random import Random
from runpy import run_path
import json

HERE = Path(__file__).resolve().parent
bitset = run_path(str(HERE / "frontier-relaxed-pawn-bitset.py"))["reachable"]
reference = run_path(str(HERE / "frontier-vb7-tempo-verify.py"))
actions, identity, cell = (reference[k] for k in ("actions", "identity", "cell"))
comparison = reference["relaxed_finish"]
rng = Random(50775)
root = cell("e1"), cell("e9"), 0, (10, 10), ()
checked = positive = 0
for _ in range(30):
    s = root
    for p in range(50):
        if p % 5 == 0:
            for horizon in (5, 9, 13):
                expected = comparison(s, horizon)
                assert bitset(s, horizon) == expected, (s, horizon)
                checked += 1
                positive += expected
        candidates = list(actions(s, identity))
        pawn = [action for action in candidates if action[0][0] not in "HV"]
        _, s = rng.choice(candidates if rng.random() < 0.45 else pawn or candidates)
        if isinstance(s, str):
            break
assert checked >= 800 and positive > 0
print(json.dumps({"checked": checked, "goalReachable": positive, "goalUnreachable": checked-positive}, indent=2))
