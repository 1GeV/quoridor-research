"""Check one adaptive A action from each of the two western positions."""
import argparse
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
ENTRY = run_path(str(HERE / "frontier-roof-open-entries.py"))
ADAPT = run_path(str(HERE / "frontier-vb7-c7-two-wall-near-closure.py"))
LEGAL, REPLAY = ADAPT["LEGAL"], ADAPT["REPLAY"]
VERIFY = ADAPT["GUARDS"]["verify"]
PROJECTED = ADAPT["direct_or_projected"]
# Locally relevant placements on the approach to the north-west pocket.
GUARDS = ("Ha5", "Ha6", "Hb5", "Hb6", "Hb7", "Hc6", "Hc7", "Va5", "Va6",
          "Vb5", "Vb6", "Vb7", "Vc5", "Vc6", "Vc7", "Vc8")


def main():
    assert not sys.flags.optimize
    parser = argparse.ArgumentParser()
    parser.add_argument("branch", choices=("Va7", "Va8"))
    parser.add_argument("--after", nargs=2, metavar=("A move", "B reply"))
    args = parser.parse_args()
    prefix = [*ENTRY["FIXTURE"]["history"], "Hb8", "c8", args.branch]
    root = REPLAY(prefix)
    assert root[:4] == ((3, 8), (8, 4), 0, (5, 5))
    suffix = ""
    if args.after:
        evidence = ENTRY["read"](f"frontier-roof-western-{args.branch}-adapt-check.json")
        first, reply = args.after
        assert reply in evidence["moves"][first]["unresolved"]
        prefix.extend(args.after)
        root = REPLAY(prefix)
        suffix = f"-{first}-{reply}"
    known = ENTRY["known_wins"]()
    choices = LEGAL(root)
    assert "A-wins" not in choices
    results = {}
    file = HERE / f"frontier-roof-western-{args.branch}{suffix}-adapt-check.json"

    ordered = sorted(move for move in choices if len(move) == 2)
    ordered += [move for move in GUARDS if move in choices]
    for move in ordered:
        replies = LEGAL(choices[move])
        policies = {}
        missing = []
        for response, child in replies.items():
            if child == "B-wins":
                missing.append(response)
                continue
            simple = ENTRY["short_proof"](child, known)
            if simple:
                policies[response] = simple
                continue
            projected = PROJECTED(child)
            if projected is None:
                missing.append(response)
                continue
            bound, leaves = VERIFY(child, projected)
            policies[response] = {"mode": "pawn projection", "half_turns": bound,
                                  "leaves": leaves, "proof": projected}
        assert set(policies).isdisjoint(missing)
        assert set(policies) | set(missing) == replies.keys()
        results[move] = {"covered": len(policies), "all": len(replies),
                         "unresolved": missing, "plans": policies}
        if not missing:
            results[move]["bound_from_entry"] = 2 + max(p["half_turns"] for p in policies.values())
        stage = file.with_suffix(".tmp")
        stage.write_text(json.dumps({"history": prefix, "first_move_menu": ordered,
                                     "moves": results}, indent=2) + "\n", encoding="utf-8")
        stage.replace(file)
        print(json.dumps({"branch": args.branch, "move": move,
                          "covered": len(policies), "all": len(replies),
                          "max": results[move].get("bound_from_entry")}), flush=True)
        if not missing:
            break


if __name__ == "__main__":
    main()
