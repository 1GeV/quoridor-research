"""Build and replay bounded guarded-route policies at one c6 representative."""
from pathlib import Path
from runpy import run_path
from functools import lru_cache
from collections import Counter
import argparse
import json
import sys

HERE = Path(__file__).resolve().parent
PILOT = run_path(str(HERE / "frontier-vb7-c6-preparation-pilot.py"))
RULES = PILOT["R"]
LEGAL = PILOT["LEGAL"]
REPLAY = PILOT["replay"]
VERIFY = PILOT["verify_finish"]
CANDIDATES = ("b6", "Vb5", "Vc5", "Va7", "Hb5", "Vb4", "c5")


@lru_cache(maxsize=16000)
def leaf(state):
    return PILOT["finish_witness"](state)


def bounded(state, depth):
    finish = leaf(state)
    if finish:
        return finish
    if not depth:
        return None
    available = LEGAL(state)
    if "A-wins" in available:
        return {"action": "A-wins"}
    for prep in CANDIDATES:
        if prep not in available:
            continue
        result = try_prep(available[prep], depth - 1)
        if result is not None:
            return {"action": prep, "replies": result}
    return None


def try_prep(child, depth):
    replies = LEGAL(child)
    if "B-wins" in replies:
        return None
    policies = {}
    gaps = {}
    for reply, state in replies.items():
        finish = leaf(state)
        if finish:
            policies[reply] = finish
        else:
            gaps[reply] = state
    if gaps and (not depth or len(gaps) > 4):
        return None
    for reply, state in gaps.items():
        follow_up = bounded(state, depth)
        if follow_up is None:
            return None
        policies[reply] = follow_up
    return policies


def verify(state, node):
    if "route" in node:
        VERIFY(state, node)
        return 2 * (len(node["route"]) - 1) - 1 + 2 * bool(node["guard"]), 1
    action = node["action"]
    positions = LEGAL(state)
    after = positions[action]
    if after == "A-wins":
        assert set(node) == {"action"}
        return 1, 1
    replies = LEGAL(after)
    assert "B-wins" not in replies and replies.keys() == node["replies"].keys()
    children = [verify(position, node["replies"][reply]) for reply, position in replies.items()]
    return 2 + max(bound for bound, _ in children), sum(count for _, count in children)


def main():
    assert not sys.flags.optimize
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=HERE / "frontier-vb7-c6-local-policy.json")
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args()
    if args.verify_only:
        result = json.loads(args.output.read_text("utf-8-sig"))
        root = REPLAY(result["history"])
    else:
        source = json.loads((HERE / "frontier-vb7-c8-funnel.json").read_text("utf-8-sig"))
        history = source["history"] + ["g4", "c7", "f4", "c6"]
        root = REPLAY(history)
        result = {"history": history, "proof": {}}
        for reply, branch in LEGAL(root).items():
            witness = None if branch == "B-wins" else bounded(branch, 2)
            if witness:
                result["proof"][reply] = witness
    frontier = LEGAL(root)
    bounds = {}
    leaves = 0
    for label, candidate in result["proof"].items():
        limit, seen = verify(frontier[label], candidate)
        bounds[label] = limit
        leaves += seen
    summary = {"all_replies": len(frontier), "verified": len(bounds), "bounds": {str(limit): n for limit, n in Counter(bounds.values()).items()},
               "leaves": leaves, "gaps": sorted(set(frontier) - set(bounds)), "per_reply": bounds}
    if args.verify_only:
        assert summary == result["summary"]
    else:
        data = {**result, "summary": summary}
        args.output.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in summary.items() if k != "per_reply"}, indent=2))


if __name__ == "__main__":
    main()
