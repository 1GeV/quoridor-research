"""Replay the remaining four protected routes at the Ve3 predecessor."""
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
FINISH = run_path(str(HERE / "195-verify-ve3-hf4-continuation.py"))
OUT = HERE / "196-ve3-other-entrance-continuations-check.json"
REPLIES = ("He4", "Vd5", "Hc5", "Hd5")


def main():
    assert sys.flags.optimize == 0
    record = sys.argv[1:2] == ["--record"]
    targets = sys.argv[2:] if record and len(sys.argv) > 2 else list(REPLIES)
    assert (record or not sys.argv[1:]) and set(targets) <= set(REPLIES)
    old = FINISH["load"](OUT.name) if OUT.exists() else {}
    assert record or old.keys() == set(REPLIES)
    result = dict(old)
    for reply in targets:
        print("Checking", reply, flush=True)
        result[reply] = FINISH["verify"](None if record else old[reply], reply, seconds=15)
        case = result[reply]
        complete = not case["zero_spent_open"] and not case["one_spent_pawn_targets_open"]
        complete &= "last_wall_finish_by" in case
        bounds = case["absolute_deadlines"].values()
        print(reply, "complete", complete, "policies", len(case["policies"]),
              "deadlines", max(bounds, default=None), case.get("last_wall_finish_by"),
              "open", case["zero_spent_open"], case["one_spent_pawn_targets_open"], flush=True)
    if record:
        OUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert old == result


if __name__ == "__main__":
    main()
