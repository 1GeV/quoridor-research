"""Try a deeper continuation after the early Ha7 placement."""
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
BASE = run_path(str(HERE / "198-verify-ve3-two-entrance-finishes.py"))
OUT = HERE / "199-ve3-early-ha7-continuation-check.json"
ACTIONS, GRAPH, REPLAY, LEAVES, load = (
    BASE[key] for key in ("ACTIONS", "GRAPH", "REPLAY", "LEAVES", "load")
)


def behind_b6(state, discovery):
    choices = LEAVES["fast_actions"]
    after = choices(state)["b6"]
    replies = {}
    for reply, child in sorted(choices(after).items(), key=lambda kv: (kv[0][0] in "HV", kv[0])):
        if not isinstance(child, tuple):
            return None
        proof = discovery.leaf(child)
        if proof is None and "c6" in choices(child):
            branches = {}
            for answer, position in choices(choices(child)["c6"]).items():
                leaf = discovery.leaf(position) if isinstance(position, tuple) else None
                if leaf is None:
                    break
                branches[answer] = leaf
            else:
                proof = {"action": "c6", "replies": branches}
        if proof is None:
            proof = discovery.cover(child, 2, 8)
        if proof is None:
            return None
        replies[reply] = proof
    return {"action": "b6", "replies": replies}


def verify(saved):
    source = load("197-ve3-he4-switch-check.json")
    initial = REPLAY(source["history"])
    state = ACTIONS(initial)["Ha7"]
    path = GRAPH["path_cells"](source["normal_route"])
    entry = BASE["ENTRY"]["inspect"](state, path, first_reply_excluded=("He4",))
    assert entry == source["tested"]["Ha7"]["normal"]
    finish = BASE["finish"](state, path, entry["half_turn"], saved, behind_b6)
    detour = load(BASE["OUT"].name)["Ha7"]["detour"]
    assert detour["complete"]
    return {"history": source["history"] + ["Ha7"], "normal": finish,
            "composed_deadline": max(finish["deadline"], detour["deadline"])
            if finish["complete"] else None}


def main():
    assert sys.flags.optimize == 0
    record = sys.argv[1:] == ["--record"]
    assert record or not sys.argv[1:]
    old = None if record else load(OUT.name)
    result = verify(old["normal"] if old else None)
    if record:
        OUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert old == result
    case = result["normal"]
    print("Proof count", len(case["live"]["policies"]), "open", case["live"]["zero_spent_open"])
    print("Full-rule deadline", result["composed_deadline"])


if __name__ == "__main__":
    main()
