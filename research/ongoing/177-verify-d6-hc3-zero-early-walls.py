"""Independently replay the zero-early-wall b5 continuation."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
PREVIOUS = run_path(str(HERE / "176-verify-d6-hc3-b5-corridor.py"))
LEAVES = run_path(str(HERE / "169-verify-d5-adaptive-residual.py"))
ACTIONS, CELL, NAME, REPLAY, load = (
    PREVIOUS[key] for key in ("ACTIONS", "CELL", "NAME", "REPLAY", "load")
)
OUTPUT = HERE / "177-d6-hc3-zero-early-walls-check.json"


def generate_policy(state, discovery):
    move = "b6"
    following = {}
    for reply, after in LEAVES["fast_actions"](LEAVES["fast_actions"](state)[move]).items():
        assert isinstance(after, tuple)
        if reply == "Ha7":
            repair = "c6"
            branches = {}
            for later, child in LEAVES["fast_actions"](LEAVES["fast_actions"](after)[repair]).items():
                assert isinstance(child, tuple)
                plan = discovery.leaf(child)
                assert plan is not None, (NAME(state[1]), reply, later)
                branches[later] = plan
            following[reply] = {"action": repair, "replies": branches}
        else:
            plan = discovery.leaf(after)
            assert plan is not None, (NAME(state[1]), reply)
            following[reply] = plan
    return {"action": move, "replies": following}


def main():
    assert sys.flags.optimize == 0
    corridor = load(PREVIOUS["OUTPUT"].name)
    initial = REPLAY(corridor["history"])
    assert len(corridor["history"]) == 49 and initial[:4] == (CELL("e5"), CELL("g4"), 1, (3, 2))
    layer = PREVIOUS["exact_projection"](initial)[0]
    assert len(layer) == 19 and sorted(map(NAME, layer)) == corridor["after_reply_64_by_early_spend"]["0"]
    generate = sys.argv[1:] == ["--generate"]
    if generate:
        policies = {}
        discovery = LEAVES["Adaptive"](40, 400000, 13000)
    else:
        assert not sys.argv[1:]
        saved = load(OUTPUT.name)
        policies = saved["policies"]
    counts = Counter()
    deadlines = {}
    for b in sorted(layer):
        key = NAME(b)
        state = (CELL("b5"), b, 0, (3, 2), initial[4])
        if generate:
            policies[key] = generate_policy(state, discovery)
        deadlines[key] = 64 + LEAVES["PREVIOUS"]["check"](state, policies[key], counts)
    assert policies.keys() == deadlines.keys()
    result = {"history": corridor["history"], "policies": policies, "checks": dict(counts),
              "deadline": max(deadlines.values()), "per_square_deadlines": deadlines}
    if generate:
        OUTPUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert result == saved
    print("Wins against all replies for", len(layer), "zero-early-wall projected squares.",
          "Deadline", result["deadline"], "counts", dict(counts))


if __name__ == "__main__":
    main()
