"""Use shared early wall subsets at the special two-spend pivots."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
BASE = run_path(str(HERE / "240-verify-d5-two-spend-special-pivot-routes.py"))
OUT = HERE / "241-d5-two-spend-special-core-routes-check.json"


def verify(saved=None):
    initial = BASE["load"](BASE["OUT"].name)
    matches = Counter()
    roots = {}
    for key in initial["open"]:
        action, _, *walls = key.split("/")
        core = action + "/" + ("Vb4" if "Vb4" in walls else "Vb5")
        square, initial_walls = BASE["ROOTS"][core]
        for w in sorted(set(walls) - set(initial_walls)):
            tag = core + "/" + w
            matches[tag] += 1
            roots[tag] = (square, tuple(sorted((*initial_walls, w))))
    roots = {k: roots[k] for k in sorted(roots) if matches[k] >= 25}
    return BASE["verify"](saved, {"history": initial["history"], "residual": initial["open"]}, roots)


def main():
    assert sys.flags.optimize == 0
    record = sys.argv[1:] == ["--record"]
    assert record or not sys.argv[1:]
    saved = None if record else BASE["load"](OUT.name)
    result = verify(saved)
    if record:
        OUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert result == saved
    print("Covered", sum(result["covered"].values()), "remaining",
          dict(Counter(key.split("/")[0] for key in result["open"])), "by", result["deadline"])


if __name__ == "__main__":
    main()
