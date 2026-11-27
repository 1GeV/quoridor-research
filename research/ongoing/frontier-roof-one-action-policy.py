"""Search one attacker action followed by an all-replies protected pawn suffix."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
P = run_path(str(HERE / "frontier-roof-protected-detour.py"))
ACTIONS, identity, protected_path = P["actions"], P["literal"], P["protected_path"]


def find_policy(case_name, horizon=15):
    cases = json.loads((HERE / "frontier-roof-six-cases.json").read_text(encoding="utf-8-sig"))
    case = next(item for item in cases if item["name"] == case_name)
    root = P["replay"](case)
    candidates = []
    for first, child in ACTIONS(root, identity):
        if isinstance(child, str):
            return {"case": case_name, "first": first, "bound": 1}
        b_replies = list(ACTIONS(child, identity))
        covered = {}
        for reply, state in b_replies:
            if isinstance(state, str):
                continue
            a, b, turn, stock, layout = state
            assert turn == 0
            path = protected_path(a, b, layout, stock[1], horizon)
            if path:
                covered[reply] = path
        if len(covered) == len(b_replies):
            return {"case": case_name, "first": first, "allBReplies": len(b_replies),
                    "routeAfterReply": covered}
        candidates.append((len(covered), first, len(b_replies), covered))
    candidates.sort(reverse=True)
    return {"case": case_name, "policyFound": False,
            "bestCandidates": [{"first": move, "protectedReplies": count, "total": total,
                                "examples": dict(list(paths.items())[:4])}
                               for count, move, total, paths in candidates[:12]]}


if __name__ == "__main__":
    print(json.dumps(find_policy("Vc7"), indent=2))

