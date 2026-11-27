"""Replay saved western roof continuations and compose covered d8 replies."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
ENTRY = run_path(str(HERE / "frontier-roof-open-entries.py"))
ADAPT = run_path(str(HERE / "frontier-vb7-c7-two-wall-near-closure.py"))
LEGAL, REPLAY = ADAPT["LEGAL"], ADAPT["REPLAY"]


def verify_leaf(state, proof, known):
    mode = proof["mode"]
    children = LEGAL(state)
    if mode == "immediate goal":
        assert children["A-wins"] == "A-wins"
        bound = 1
    elif mode == "Vb7 certificate":
        assert state == REPLAY(proof["reference"]) and proof == known[state]
        bound = known[state]["half_turns"]
    elif mode == "Stage 80 roof repair":
        checked = ENTRY["STAGE80"]["continuation"](state)
        assert checked and all(proof[key] == value for key, value in checked.items())
        bound = checked["bound"]
    elif mode == "pawn projection":
        bound, leaves = ADAPT["GUARDS"]["verify"](state, proof["proof"])
        assert proof["leaves"] == leaves
    else:
        assert mode in ("ordinary route", "wall and ordinary route")
        wall = proof["wall"]
        assert (mode == "wall and ordinary route") == bool(wall)
        after = children[wall] if wall else state
        path = tuple(ENTRY["GUARD"]["CELL"](square) for square in proof["route"])
        ENTRY["VERIFY"](after, path)
        bound = 2 * len(path) - 3 + 2 * bool(wall)
    assert bound == proof["half_turns"] and bound > 0
    return bound


def replay_move(state, move, row, known, fallback=None):
    children = LEGAL(LEGAL(state)[move])
    proofs = row["plans"]
    missing = set(row["unresolved"])
    assert "B-wins" not in proofs
    assert children.keys() == proofs.keys() | missing
    assert proofs.keys().isdisjoint(missing)
    assert len(children) == row["all"] and len(proofs) == row["covered"]
    bounds = {reply: verify_leaf(children[reply], item, known) for reply, item in proofs.items()}
    if fallback:
        for reply in missing:
            continued = fallback.get(children[reply])
            if continued is not None:
                bounds[reply] = continued
    gaps = sorted(children.keys() - bounds.keys())
    bound = 2 + max(bounds.values()) if not gaps else None
    if "bound_from_entry" in row:
        assert bound == row["bound_from_entry"]
    return bounds, gaps, bound


def main():
    assert not sys.flags.optimize
    read = ENTRY["read"]
    parent_history = ENTRY["FIXTURE"]["history"]
    parent = REPLAY(parent_history)
    legal = LEGAL(parent)
    known = ENTRY["known_wins"]()
    western = read("frontier-roof-open-entries-check.json")
    previous = read("frontier-roof-predecessor-composed-check.json")
    assert western["parent_history"] == previous["history"] == parent_history
    checked = dict(previous["bound_after_reply_half_turns"])
    residual = {}
    detail = {}

    for branch, first in (("Va7", "Vc7"), ("Va8", "Vc7")):
        data = read(f"frontier-roof-western-{branch}-adapt-check.json")
        history = [*parent_history, "Hb8", "c8", branch]
        root = REPLAY(history)
        assert data["history"] == history
        assert root == REPLAY([*parent_history, branch, "c8", "Hb8"])
        row = data["moves"][first]
        lower = {}
        for reply in row["unresolved"]:
            candidate = HERE / f"frontier-roof-western-{branch}-{first}-{reply}-adapt-check.json"
            if not candidate.exists():
                continue
            child_file = read(candidate.name)
            child_history = [*history, first, reply]
            child = REPLAY(child_history)
            assert child_file["history"] == child_history and child == LEGAL(LEGAL(root)[first])[reply]
            for action, continuation in child_file["moves"].items():
                if continuation["unresolved"]:
                    continue
                _, gaps, bound = replay_move(child, action, continuation, known)
                assert not gaps
                lower[child] = bound
                break
        bounds, gaps, bound = replay_move(root, first, row, known, lower)
        if bound is not None:
            residual[root] = bound
        detail[branch] = {"action": first, "checked": len(bounds), "all": row["all"],
                          "unresolved": gaps, "bound_from_entry": bound,
                          "direct_methods": dict(Counter(p["mode"] for p in row["plans"].values()))}

    for branch in ("Hb8", "Va7", "Va8"):
        row = western["entries"][branch + "/c8"]
        adjusted = {"plans": row["proofs"], "unresolved": row["unresolved"],
                    "all": row["total_replies"], "covered": row["verified_wins"]}
        bounds, gaps, bound = replay_move(legal[branch], "c8", adjusted, known, residual)
        detail[branch + "/c8"] = {"checked": len(bounds), "all": adjusted["all"],
                                "unresolved": gaps, "bound_after_B_first_wall": bound}
        if bound is not None:
            checked[branch] = bound
    assert len(legal) == 106
    uncovered = sorted(legal.keys() - checked.keys())
    assert len(checked) == 106 - len(uncovered) and "Va7" in checked
    report = {"history": parent_history, "local_results": detail,
              "certified_A_wins": len(checked), "legal_replies": len(legal),
              "unresolved": uncovered, "bound_after_reply_half_turns": dict(sorted(checked.items()))}
    target = HERE / "frontier-roof-western-composed-check.json"
    temporary = target.with_suffix(".tmp")
    temporary.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    temporary.replace(target)
    print(json.dumps({k: v for k, v in report.items() if k not in ("history", "bound_after_reply_half_turns")}))


if __name__ == "__main__":
    main()
