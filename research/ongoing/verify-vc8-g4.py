"""Enumerate the g4 reply frontier and replay its winning certificates."""
import argparse
import json
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
SHARED = run_path(str(HERE / "vc8-one-wall-shared-policy.py"))
FULL = run_path(str(HERE / "frontier-verify.py"))


def load(name):
    return json.loads((HERE / name).read_text(encoding="utf-8-sig"))


def roots():
    prepared = SHARED["entries"]("g4")
    prefixes = {tuple(history[:-2]) for history in prepared["histories"].values()}
    prefix, = prefixes
    moves = SHARED["ACTIONS"](SHARED["REPLAY"](prefix))
    assert len(prefix) == 57 and all(not isinstance(child, str) for child in moves.values())
    return prepared, prefix, moves


def cases(prefix, labels):
    return [{"name": label, "initial": [10, 10], "history": [*prefix, label]}
            for label in sorted(labels)]


def verify(prepared, prefix, moves):
    walls = {label for label in moves if label.startswith(("H", "V"))}
    exceptions = set(prepared["preparation_illegal"])
    assert len(walls) == 75 and exceptions == {"Hc3", "Vb3", "Vb4"}
    assert walls - exceptions == prepared["histories"].keys()
    index = load("vc8-one-wall-g4-complete-index.json")
    assert index["screened"] == len(walls - exceptions)
    verified = {}
    batches = []
    for batch in index["batches"]:
        certificate = load(batch["file"])
        assert certificate["defender_square"] == "g4"
        assert certificate["group"] == batch["layouts"]
        report = SHARED["verify"](certificate)
        variants = report["verified_variants"]
        assert report["win_by_half_turn"] == 83 and not verified.keys() & variants.keys()
        verified.update(variants)
        batches.append({"file": batch["file"], "layouts": len(variants),
                        "shared_rows": report["shared_live_policy_rows"],
                        "per_layout_rows": sum(row["live_policy_rows"] for row in variants.values())})
    assert verified.keys() == walls - exceptions

    def check_full(file, labels):
        results = load(file)["results"]
        assert len(results) == len(labels) and {item["name"] for item in results} == labels
        for item in results:
            assert item["initial"] == [10, 10] and item["history"] == [*prefix, item["name"]]
        return [FULL["verify"](item) for item in results]

    extra = check_full("vc8-one-wall-preparation-exceptions-result.json", exceptions)
    assert all(row["outcome"] == "A" and row["half_turn_bound"] <= 7 for row in extra)
    pawns = check_full("vc8-g4-pawn-result.json", moves.keys() - walls)
    unresolved = [row["name"] for row in pawns if row["outcome"] != "A"]
    deadlines = [83, *(58 + row["half_turn_bound"] for row in extra + pawns if row["outcome"] == "A")]
    return {"prefix": prefix, "legal_replies": len(moves), "legal_wall_replies": len(walls),
            "prepared_wall_replies": len(verified), "wall_exceptions": extra,
            "pawn_replies": pawns, "unresolved_replies": unresolved,
            "win_by_half_turn_for_verified_replies": max(deadlines), "batches": batches,
            "shared_replay_states": sum(row["states"] for row in verified.values()),
            "shared_replay_transitions": sum(row["transitions"] for row in verified.values())}


def main():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixtures", choices=("exceptions", "pawns"))
    args = parser.parse_args()
    prepared, prefix, moves = roots()
    if args.fixtures:
        labels = (prepared["preparation_illegal"] if args.fixtures == "exceptions"
                  else [label for label in moves if not label.startswith(("H", "V"))])
        result = cases(prefix, labels)
    else:
        result = verify(prepared, prefix, moves)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
