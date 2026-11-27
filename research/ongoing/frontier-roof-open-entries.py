"""Enumerate the immediate remaining roof obligations and verify local wins."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
GUARD = run_path(str(HERE / "frontier-vb7-c6-guarded-routes.py"))
STAGE80 = run_path(str(HERE / "80-verify-roof-wall-repair.py"))
FIXTURE = run_path(str(HERE / "frontier-roof-predecessor-cases.py"))
LEGAL, NAME, ROUTE, VERIFY = (GUARD[k] for k in ("LEGAL", "NAME", "route", "verify_route"))
INITIAL = ((5, 1), (5, 9), 0, (10, 10), ())
ENTRIES = {
    "Hb8": ("c8",),
    "Va7": ("c8",),
    "Va8": ("c8",),
    "Vc7": ("d7", "e8"),
}


def read(name):
    return json.loads((HERE / name).read_text("utf-8-sig"))


def known_wins():
    data = read("frontier-vb7-c8-first-reply-census-check.json")
    actions = data["history"]
    assert actions == [*FIXTURE["history"], "Vb7", "c8", "Hb8", "Vc7"]
    bound = data["win_bound_from_after_Vb7"]
    assert not data["unresolved"] and bound == 95
    root = INITIAL
    known = {}
    for index, action in enumerate(actions, 1):
        root = LEGAL(root)[action]
        if index in (34, 36, 37):
            known[root] = {
                "mode": "Vb7 certificate", "reference": actions[:index],
                "half_turns": bound - (index - 34),
            }
    children = LEGAL(root)
    assert len(children) == data["fully_verified"] == 92
    assert children.keys() == data["certainty"].keys()
    for reply, child in children.items():
        result = data["certainty"][reply]
        known[child] = {"mode": "Vb7 certificate", "reference": [*actions, reply],
                        "half_turns": result["bound_after_B_reply"]}
    return known


def route_proof(state, path, wall=None):
    VERIFY(state, path)
    return {"mode": "ordinary route" if wall is None else "wall and ordinary route",
            "wall": wall, "route": list(map(NAME, path)),
            "half_turns": 2 * (len(path) - 1) - 1 + (2 if wall else 0)}


def short_proof(state, known):
    if state in known:
        return known[state]
    next_moves = LEGAL(state)
    if "A-wins" in next_moves:
        return {"mode": "immediate goal", "half_turns": 1}
    path = ROUTE(state)
    if path:
        return route_proof(state, path)
    repair = STAGE80["continuation"](state)
    if repair:
        return {"mode": "Stage 80 roof repair", "half_turns": repair["bound"], **repair}
    winner = None
    for label, after in next_moves.items():
        if len(label) != 3:
            continue
        path = ROUTE(after)
        if path:
            proof = route_proof(after, path, label)
            if winner is None or proof["half_turns"] < winner["half_turns"]:
                winner = proof
            if winner["half_turns"] == 3:
                break
    return winner


def main():
    assert not sys.flags.optimize
    parent = FIXTURE["state"]
    known = known_wins()
    initial_replies = LEGAL(parent)
    assert len(initial_replies) == 106
    results = {}
    for opening_reply, tries in ENTRIES.items():
        root = initial_replies[opening_reply]
        options = LEGAL(root)
        for first in tries:
            state = options[first]
            responses = LEGAL(state)
            wins = {}
            for reply, child in responses.items():
                proof = None if child == "B-wins" else short_proof(child, known)
                if proof:
                    wins[reply] = proof
            unresolved = sorted(responses.keys() - wins.keys())
            row = {"total_replies": len(responses), "verified_wins": len(wins),
                   "unresolved": unresolved, "max_half_turns_after_reply":
                   max((w["half_turns"] for w in wins.values()), default=None),
                   "methods": dict(Counter(x["mode"] for x in wins.values())),
                   "proofs": wins}
            results[opening_reply + "/" + first] = row
            print(json.dumps({k: v for k, v in row.items() if k != "proofs"}
                             | {"line": [opening_reply, first]}), flush=True)
    by_state = {}
    western_cases = ("Hb8", "Va7", "Va8")
    for opening_reply in western_cases:
        first = "c8"
        replies = LEGAL(LEGAL(initial_replies[opening_reply])[first])
        row = results[opening_reply + "/" + first]
        for reply in row["unresolved"]:
            child = replies[reply]
            assert child[:4] == ((3, 8), (8, 4), 0, (5, 5))
            by_state.setdefault(child, []).append([opening_reply, first, reply])
    assert len(by_state) == 2
    assert sorted(sorted(histories) for histories in by_state.values()) == [
        [["Hb8", "c8", "Va7"], ["Va7", "c8", "Hb8"]],
        [["Hb8", "c8", "Va8"], ["Va8", "c8", "Hb8"]],
    ]
    residual = [{"histories_after_d8": sorted(histories),
                 "position": [NAME(state[0]), NAME(state[1]), "A"],
                 "reserves": list(state[3]),
                 "walls": [wall[0] + NAME(wall[1:]) for wall in state[4]]}
                for state, histories in by_state.items()]
    report = {"parent_history": FIXTURE["history"], "reference_states": len(known),
              "entries": results, "western_residual": residual}
    print(json.dumps({"western_residual": residual}), flush=True)
    destination = HERE / "frontier-roof-open-entries-check.json"
    temporary = destination.with_suffix(".tmp")
    temporary.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    temporary.replace(destination)


if __name__ == "__main__":
    main()
