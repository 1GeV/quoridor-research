"""Close the three remaining replies at the V(c,7) b6 predecessor."""
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
PRIOR = run_path(str(HERE / "127-verify-vc7-b6-transfer.py"))
ACTIONS, REPLAY, CELL = (PRIOR[k] for k in ("ACTIONS", "REPLAY", "CELL"))
OUT = HERE / "128-vc7-b6-complete-check.json"


def one_exchange(state, move):
    after = ACTIONS(state)[move]
    assert isinstance(after, tuple)
    replies = ACTIONS(after)
    children = {}
    for label, child in replies.items():
        assert isinstance(child, tuple)
        plan = PRIOR["find_leaf"](child)
        assert plan is not None, (move, label)
        children[label] = plan
    proof = {"A_move": move, "plans": children, "bound": 2 + max(leaf[0] for leaf in children.values())}
    assert PRIOR["verify_plan"](state, proof) == proof["bound"]
    return proof


def main():
    assert not sys.flags.optimize
    prior = json.loads(PRIOR["OUT"].read_text(encoding="utf-8"))
    history = prior["history"]
    root = REPLAY(history)
    assert len(history) == 51 and root[:4] == (CELL("b6"), CELL("c4"), 1, (4, 5))
    remaining = prior["first_uncovered_replies"]
    replies = ACTIONS(root)
    assert set(remaining) == {"c5", "Ha7", "Vb6"}
    assert replies.keys() == prior["plans"].keys() | remaining.keys()
    assert len(replies) == 93

    covered = {}
    covered["Vb6"] = one_exchange(replies["Vb6"], "Va7")
    covered["Ha7"] = one_exchange(replies["Ha7"], "Hb5")
    secondary = ACTIONS(ACTIONS(replies["c5"])["b7"])
    extra = {}
    for label, child in secondary.items():
        if label == "Ha7":
            extra[label] = one_exchange(child, "Hb5")
        else:
            leaf = PRIOR["find_leaf"](child)
            assert leaf is not None, label
            extra[label] = leaf
    bounds = [plan[0] if isinstance(plan, list) else plan["bound"] for plan in extra.values()]
    covered["c5"] = {"A_move": "b7", "plans": extra, "bound": 2 + max(bounds)}
    limits = {first: PRIOR["verify_plan"](replies[first], proof) for first, proof in covered.items()}
    assert [len(covered[key]["plans"]) for key in ("Vb6", "Ha7", "c5")] == [84, 85, 93]
    assert len(covered["c5"]["plans"]["Ha7"]["plans"]) > 0

    winning_bound = max(prior["summary"]["bound_from_half_turn_51"], 1 + max(limits.values()))
    examples = {first: history + [first, proof["A_move"]] for first, proof in covered.items()}
    for first, path in examples.items():
        assert REPLAY(path) == ACTIONS(replies[first])[covered[first]["A_move"]]
    assert REPLAY(history + ["c5", "b7", "Ha7"]) == REPLAY(history + ["Ha7", "b7", "c5"])
    result = {"history": history, "first_reply_count": len(replies), "extra_policies": covered,
              "example_histories": examples, "bounds_after_initial_B_reply": limits,
              "bound_from_half_turn_51": winning_bound, "latest_winning_half_turn": 51 + winning_bound}
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print("All 93 replies covered. Added bounds:", limits, "latest half-turn:", 51 + winning_bound)


if __name__ == "__main__":
    main()

