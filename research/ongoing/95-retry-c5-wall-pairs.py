"""Transfer the b5 repairs through one extra defender turn at c5."""
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
DIRECT = run_path(str(HERE / "94-replay-b5-direct-finishes.py"))
LOAD, REPLAY, ACTIONS, ROUTE = (DIRECT[k] for k in ("LOAD", "REPLAY", "ACTIONS", "ROUTE"))
REPAIRS = DIRECT["REPAIRS"]
APPLY_WALL = DIRECT["RULES"]["put_wall"]
CANDIDATE = DIRECT["BASE"]["candidate_plan"]


def transfer(state, west_templates, first_reply, reply):
    candidates = [
        ("Va7", "b5 b6 b7 b8 b9"),
        (None, "b5 b6 b7 b8 b9"),
    ]
    for label in (reply, first_reply):
        if label in REPAIRS and REPAIRS[label] not in candidates:
            candidates.append(REPAIRS[label])
    for repair, route in candidates:
        result = ROUTE(state, route, repair)
        if result is not None:
            return result
    repair = APPLY_WALL(state, "Vb8")
    if repair is None:
        return None
    responses = {}
    for b_reply, child in ACTIONS(repair).items():
        if not isinstance(child, tuple):
            return None
        for wall, path in west_templates:
            result = ROUTE(child, path, wall)
            if result is not None:
                responses[b_reply] = result
                break
        else:
            return None
    return 2 + max(plan[0] for plan in responses.values()), "Vb8", responses


def main():
    assert not sys.flags.optimize
    stage_94 = LOAD("94-b5-complete-replay.json")
    history = stage_94["history"][:-2]
    root = REPLAY(history)
    assert root[:4] == ((3, 5), (5, 4), 1, (4, 5))
    fixtures = list(dict.fromkeys((wall, " ".join(route))
                                  for _, wall, route in stage_94["after_repair"].values()))
    baseline = LOAD("95-c5-b5-transfer-check.json")
    covered, uncovered = dict(baseline["covered"]), {}
    for first_reply, child in ACTIONS(root).items():
        if first_reply in covered:
            continue
        if not isinstance(child, tuple):
            uncovered[first_reply] = "B finishes"
            continue
        if first_reply == "d4":
            assert ACTIONS(child)["b5"] == REPLAY(stage_94["history"])
            covered[first_reply] = ["stage94", 1 + stage_94["bound_from_B_turn"]]
            continue
        b5 = ACTIONS((child[0], child[1], child[2], (0, 0), child[4])).get("b5")
        if b5 is None:
            uncovered[first_reply] = "b5 illegal"
            continue
        next_state = (*b5[:3], child[3], child[4])
        policy = {}
        for reply, fixed in ACTIONS(next_state).items():
            if not isinstance(fixed, tuple):
                break
            result = transfer(fixed, fixtures, first_reply, reply)
            if result is None:
                discovery = CANDIDATE(fixed, 9)
                if discovery is not None:
                    result = (discovery[0], discovery[1], " ".join(discovery[2]))
            if result is None:
                break
            policy[reply] = result
        else:
            covered[first_reply] = [2 + max(plan[0] for plan in policy.values()), policy]
            continue
        uncovered[first_reply] = {"first_uncovered_reply_to_b5": reply}
    out = {"history": history, "covered": covered, "unproved": uncovered}
    (HERE / "95-c5-b5-transfer-extra-check.json").write_text(json.dumps(out, separators=(",", ":")) + "\n",
                                                     encoding="utf-8")
    print("Covered", len(covered), "out of", len(covered) + len(uncovered))
    print("Unproved", uncovered)


if __name__ == "__main__":
    main()
