"""Construct the exact adversarial frontier one turn before Stage 75."""
from pathlib import Path
from runpy import run_path
import sys, json

HERE = Path(__file__).resolve().parent
stage = run_path(str(HERE / '75-verify-funneling-wall.py'))
F = run_path(str(HERE / 'frontier-verify.py'))
h = stage["h"]
prefix = [*stage["BASE"]["prefix"],
          (h("b", 2), "d4"), (h("f", 2), "d3"),
          (("V", 1, 3), "e3"), (h("h", 2), "f3"),
          ("g8", "g3"), ("f8", "h3"), ("e8", "h4")]
sq = lambda p: chr(96 + p[0]) + str(p[1])
notation = lambda p: p if isinstance(p, str) else p[0] + sq(p[1:])
history = [notation(p) for pair in prefix for p in pair] + ["d8"]
assert len(history) == 33
state = (5, 1), (5, 9), 0, (10, 10), ()
id_ = lambda *args: args
for move in history:
    state = dict(F["actions"](state, id_))[move]
assert state[:4] == ((4, 8), (8, 4), 1, (5, 7))
cases = []
for action, child in F["actions"](state, id_):
    assert not isinstance(child, str)
    a,b,turn,stocks,layout = child
    cases.append({"name":action, "initial":[10,10], "history":[*history,action],
                  "position":[sq(a),sq(b),"AB"[turn]], "reserves":stocks})
assert len({x["name"] for x in cases}) == len(cases)
if __name__ == "__main__":
    print(json.dumps(cases, indent=2))
