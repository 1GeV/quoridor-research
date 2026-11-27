"""Add proof-checked repairs to the guarded-route policy at the c6 representative."""
from pathlib import Path
from runpy import run_path
import argparse
import json
from functools import lru_cache
import sys

HERE = Path(__file__).resolve().parent
BASE = run_path(str(HERE / "frontier-vb7-c6-local-policy.py"))
CONTACT = run_path(str(HERE / "frontier-contact-guard.py"))
LEGAL, REPLAY = (BASE[name] for name in ("LEGAL", "REPLAY"))
CELL = CONTACT["G"]["CELL"]
BASE_RESULT = HERE / "frontier-vb7-c6-local-policy.json"
OUTPUT = HERE / "frontier-vb7-c6-contact-policy.json"
PREPARATIONS = ("c5", "c4", "b4", "Vc4", "Vc5", "Va7", "Hb6", "Va6", "Va8", "Hb4", "Ha5",
                "Vb4", "Ha4", "Vd5", "Hc4")


@lru_cache(maxsize=12000)
def leaf(state):
    return BASE["leaf"](state) or CONTACT["find_leaf"](state)


def pure_tail(state, move):
    child = LEGAL(state)[move]
    proof = {}
    for reply, after in LEGAL(child).items():
        witness = None if after == "B-wins" else leaf(after)
        if not witness:
            return None
        proof[reply] = witness
    return {"action": move, "replies": proof}


def narrow_tail(state, move, gap_limit):
    child = LEGAL(state)[move]
    if child == "A-wins":
        return {"action": "A-wins"}, []
    proof, hard = {}, {}
    for reply, after in LEGAL(child).items():
        part = None if after == "B-wins" else leaf(after)
        if part:
            proof[reply] = part
        else:
            hard[reply] = after
            if len(hard) > gap_limit:
                return None, None
    gaps = []
    for reply, after in hard.items():
        witness = None
        if after != "B-wins":
            candidates = LEGAL(after)
            for prep in PREPARATIONS:
                if prep in candidates:
                    witness = pure_tail(after, prep)
                    if witness:
                        break
        if witness:
            proof[reply] = witness
        else:
            gaps.append(reply)
    return {"action": move, "replies": proof}, gaps


def verify(state, node):
    if "route" in node:
        if node.get("projected"):
            guard = node["guard"]
            if guard:
                state = LEGAL(state)[guard]
            CONTACT["verify_route"](state, tuple(map(CELL, node["route"])),
                                    both_routes=node.get("both_routes", False))
            return 2 * (len(node["route"]) - 1) - 1 + 2 * bool(guard), 1
        return BASE["verify"](state, node)
    action = node["action"]
    first = LEGAL(state)[action]
    if first == "A-wins":
        assert set(node) == {"action"}
        return 1, 1
    descendants = LEGAL(first)
    assert "B-wins" not in descendants and descendants.keys() == node["replies"].keys()
    pieces = [verify(after, node["replies"][reply]) for reply, after in descendants.items()]
    return 2 + max(bound for bound, _ in pieces), sum(count for _, count in pieces)


def main():
    assert not sys.flags.optimize
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify-only", action="store_true")
    parser.add_argument("--scan-vb5", action="store_true")
    args = parser.parse_args()

    source = OUTPUT if args.verify_only else BASE_RESULT
    data = json.loads(source.read_text("utf-8-sig"))
    root = REPLAY(data["history"])
    replies = LEGAL(root)
    if not args.verify_only:
        va6 = pure_tail(replies["Va6"], "Vc5")
        assert va6
        data["proof"]["Va6"] = va6
        if args.scan_vb5:
            vb5 = replies["Vb5"]
            pilot = {}
            for chosen in ("Va7", "Hb6", "Vc4", "Vc5", "c5"):
                if chosen not in LEGAL(vb5):
                    continue
                start = LEGAL(LEGAL(vb5)[chosen])
                parts = {}
                for reply, after in start.items():
                    if after == "B-wins":
                        continue
                    witness = leaf(after)
                    if not witness:
                        movements = LEGAL(after)
                        for prep in ("c5", "c4", "Vc4", "Va7", "Hb6", "Vc5"):
                            if prep not in movements:
                                continue
                            piece, gaps = narrow_tail(after, prep, 4)
                            if gaps == []:
                                witness = piece
                                break
                    if witness:
                        verify(after, witness)
                        parts[reply] = witness
                unresolved = sorted(set(start) - set(parts))
                pilot[chosen] = {"count": len(parts), "gaps": unresolved}
                print(chosen, len(parts), len(unresolved), flush=True)
                if not unresolved:
                    data["proof"]["Vb5"] = {"action": chosen, "replies": parts}
                    break
            data["vb5_pilot"] = pilot

    results = {action: verify(replies[action], node) for action, node in data["proof"].items()}
    summary = {"all_replies": len(replies), "verified": len(results),
               "gaps": sorted(set(replies) - set(results)),
               "worst_bound_from_B_turn_over_verified_replies": 1 + max(t for t, _ in results.values()),
               "leaves": sum(n for _, n in results.values())}
    if args.verify_only:
        assert summary == data["contact_summary"]
    else:
        data["contact_summary"] = summary
        OUTPUT.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == "__main__":
    main()
