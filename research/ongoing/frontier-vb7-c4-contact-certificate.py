"""Build a rank certificate for the c4 pawn-contact arrival."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
from runpy import run_path
import argparse
import json
import sys

HERE = Path(__file__).resolve().parent
C4 = run_path(str(HERE / "frontier-vb7-c4-after-double-cut.py"))
POLICY = C4["POLICY"]
LEGAL, REPLAY = POLICY["LEGAL"], POLICY["REPLAY"]
WALLS = ("Va7", "Va6", "Hb6", "Hb5", "Ha7", "Hb7", "Va8", "Ha6", "Va5", "Hc3", "Vc4")
ORDERED = ("b4", "b5", "b6", "b7", "a5", "a6", "a7", "c3", "c5", *WALLS)


@lru_cache(maxsize=12000)
def proof(state, depth, allow_both_routes=False):
    def finish_at(position):
        witness = POLICY["leaf"](position)
        if witness is None and allow_both_routes:
            witness = POLICY["CONTACT"]["find_leaf"](position, both_routes=True)
        return witness
    if finish := finish_at(state):
        return finish
    if depth <= 0:
        return None
    own = LEGAL(state)
    if "A-wins" in own:
        return {"action": "A-wins"}
    candidates = (*ORDERED, *(name for name in own if len(name) == 2 and name not in ORDERED))
    for action in candidates:
        if action not in own:
            continue
        defenses = LEGAL(own[action])
        if "B-wins" in defenses:
            continue
        selected, missing = {}, {}
        for defense, after in defenses.items():
            if finish := finish_at(after):
                selected[defense] = finish
            else:
                missing[defense] = after
                if len(missing) > (3 if depth > 1 else 0):
                    break
        else:
            for defense, after in missing.items():
                tail = proof(after, depth - 1, allow_both_routes)
                if tail is None:
                    break
                selected[defense] = tail
            else:
                return {"action": action, "replies": selected}
    return None


def main():
    assert not sys.flags.optimize
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify-only", action="store_true")
    parser.add_argument("--repair-both-routes", action="store_true")
    args = parser.parse_args()
    base_output = HERE / "frontier-vb7-c4-contact-certificate.json"
    output = (HERE / "frontier-vb7-c4-contact-both-routes.json"
              if args.repair_both_routes else base_output)
    reports = json.loads((HERE / "frontier-vb7-c4-after-double-cut-scan.json").read_text("utf-8"))
    history = reports["history"] + ["e4", "c5", "d4", "c4"]
    source = REPLAY(history)
    successors = LEGAL(source)
    if args.verify_only:
        saved = json.loads(output.read_text("utf-8"))
        assert saved["history"] == history
        found = saved["replies"]
    elif args.repair_both_routes:
        saved = json.loads(base_output.read_text("utf-8"))
        assert saved["history"] == history
        found = saved["replies"]
        for defense in saved["summary"]["gaps"]:
            print("Checking", defense, flush=True)
            if witness := proof(successors[defense], 7, True):
                found[defense] = witness
    else:
        found = {}
        for reply, after in successors.items():
            if after != "B-wins" and (witness := proof(after, 5)):
                found[reply] = witness
    checked = {reply: POLICY["verify"](successors[reply], witness)
               for reply, witness in found.items()}
    info = {"verified": len(checked), "replies": len(successors),
            "gaps": sorted(set(successors) - set(checked)),
            "ranked_leaves": sum(count for _, count in checked.values()),
            "bounds_after_reply": {k: n for k, n in Counter(bound for bound, _ in checked.values()).items()},
            "worst_bound_from_B_turn_over_verified_replies": 1 + max(bound for bound, _ in checked.values())}
    info["bounds_after_reply"] = {str(k): v for k, v in info["bounds_after_reply"].items()}
    if args.verify_only:
        assert saved["summary"] == info
    else:
        output.write_text(json.dumps({"history": history, "summary": info, "replies": found},
                                     indent=2) + "\n", encoding="utf-8")
    print(json.dumps(info, indent=2), flush=True)


if __name__ == "__main__":
    main()
