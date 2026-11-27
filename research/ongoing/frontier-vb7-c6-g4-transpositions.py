"""Compose reusable exact replies at the V(b,7) c6 frontier."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
NEIGHBORS = run_path(str(HERE / "frontier-vb7-c6-pawn-neighbors.py"))
POLICY = NEIGHBORS["GUARDS"]
LEGAL, REPLAY = (NEIGHBORS[name] for name in ("LEGAL", "REPLAY"))
BRANCH_FILES = (
    "frontier-vb7-c6-pawn-neighbors.json",
    "frontier-vb7-c6-g4-wall-neighbors-0-12.json",
    "frontier-vb7-c6-g4-wall-neighbors-12-76.json",
)


def read(name):
    return json.loads((HERE / name).read_text("utf-8-sig"))


def label(history):
    return history[-2]


def main():
    assert not sys.flags.optimize
    parser = argparse.ArgumentParser()
    parser.add_argument('--partial', action='store_true', help='Audit the currently saved subset of arrivals.')
    args = parser.parse_args()
    base = read("frontier-vb7-c8-funnel.json")["history"]
    parent = REPLAY([*base, "g4", "c7"])
    expected = LEGAL(parent)
    assert len(expected) == 92 and "B-wins" not in expected
    cases = [read("frontier-vb7-c6-contact-policy.json")]
    cases.extend(item for name in BRANCH_FILES for item in read(name))
    roots = {}
    witnesses = defaultdict(list)
    for case in cases:
        history = case["history"]
        reply = label(history)
        assert history == [*base, "g4", "c7", reply, "c6"]
        assert reply not in roots
        state = REPLAY(history)
        assert LEGAL(expected[reply])["c6"] == state and state[2] == 1
        roots[reply] = (case, LEGAL(state))
        for defense, proof in case["proof"].items():
            answer = roots[reply][1][defense]
            assert answer != "B-wins"
            witnesses[answer].append((reply, defense, proof))
    assert roots.keys() <= expected.keys()
    if not args.partial:
        assert roots.keys() == expected.keys()

    # An exact state includes both squares, side to move, stocks and wall
    # layout. Reusing a policy at this state avoids any projection argument.
    checked = {}
    summaries = {}
    for reply, (case, defenses) in roots.items():
        transfers = {}
        ranks = []
        leaves = 0
        gaps = []
        for defense, after in defenses.items():
            if defense in case["proof"]:
                source = reply, defense, case["proof"][defense]
            elif after in witnesses:
                source = witnesses[after][0]
                transfers[defense] = list(source[:2])
            else:
                gaps.append(defense)
                continue
            earlier_reply, earlier_defense, proof = source
            assert roots[earlier_reply][1][earlier_defense] == after
            key = earlier_reply, earlier_defense
            if key not in checked:
                checked[key] = POLICY["verify"](after, proof)
            bound, count = checked[key]
            ranks.append(bound)
            leaves += count
        assert len(ranks) == len(defenses) - len(gaps)
        summaries[reply] = {
            "legal_defenses": len(defenses), "covered": len(ranks),
            "transfers": transfers, "unresolved": sorted(gaps),
            "bound_over_covered": 1 + max(ranks, default=0),
            "route_leaves_with_multiplicity": leaves,
        }
    result = {
        "parent_history": [*base, "g4", "c7"],
        "expected_c6_arrivals": len(expected),
        "c6_arrivals": len(roots),
        "fully_covered": sum(not entry["unresolved"] for entry in summaries.values()),
        "transpositions_used": sum(len(entry["transfers"]) for entry in summaries.values()),
        "remaining_defenses": dict(sorted(Counter(
            defense for entry in summaries.values() for defense in entry["unresolved"]
        ).items())),
        "verified_source_policies": len(checked),
        "arrivals_by_parent_reply": summaries,
    }
    suffix = '-partial' if args.partial else ''
    destination = HERE / f'frontier-vb7-c6-g4-transpositions{suffix}-check.json'
    output = json.dumps(result, indent=2) + "\n"
    temporary = destination.with_suffix(".tmp")
    temporary.write_text(output, encoding="utf-8")
    temporary.replace(destination)
    print(json.dumps({key: value for key, value in result.items()
                      if key not in ("parent_history", "arrivals_by_parent_reply")}, indent=2))


if __name__ == "__main__":
    main()
