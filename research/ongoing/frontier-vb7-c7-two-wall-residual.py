"""Check the residual wall pairs by their known cut and guard exceptions."""
from argparse import ArgumentParser
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
ADAPT = run_path(str(HERE / "frontier-vb7-c7-two-wall-near-closure.py"))
FRONTIER = run_path(str(HERE / "frontier-vb7-c7-two-wall.py"))
VERIFY = ADAPT["GUARDS"]["verify"]
SHARED_AGENT_SCOPE = frozenset(("Vc3", "Vc4"))
PREFERRED = {"Vb5": ("Vc5", "Vd3", "Vd5", "Hc4", "Hc5"),
             "Hc5": ("Vb4", "Va7", "Vc4"),
             "Va6": ("Vc5", "Vc4", "b7"),
             "Va8": ("Vc5", "Ha6", "Vc4")}


def read(path):
    return json.loads((HERE / path).read_text("utf-8"))


def commit_json(name, payload):
    output = HERE / name
    staging = output.with_suffix(".tmp")
    staging.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    staging.replace(output)


def main():
    assert not sys.flags.optimize
    parser = ArgumentParser()
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--start", type=int, default=0)
    parser.add_argument("--count", type=int, default=60)
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    base, groups = FRONTIER["make_frontier"](False)
    by_pair = {tuple(pair[0]): (state, pair) for state, pair in groups}
    plan_name = f"frontier-vb7-c7-residual-plan-{args.seed}.json"
    if not (HERE / plan_name).exists():
        assert not args.replay and args.start == 0
        census = read("frontier-vb7-c7-pair-census.json")
        assert census["history"] == base
        pending = [(first, second) for first, record in census["by_first"].items()
                   for second in record["unresolved"]
                   if first < second and len(first) == len(second) == 3]
        cohort = sorted(pair for pair in pending if SHARED_AGENT_SCOPE.isdisjoint(pair))
        # Group by the structural reason for missing the shared Hb5 policy.
        order = {wall: i for i, wall in enumerate(PREFERRED)}
        cohort.sort(key=lambda pair: (min(order.get(wall, len(order)) for wall in pair), pair))
        assert all(pair in by_pair for pair in cohort)
        commit_json(plan_name, {"history": base, "pairs": cohort,
                                "total_two_wall_obligations": len(pending)})
    plan = read(plan_name)
    assert plan["history"] == base
    assert args.start >= 0 and args.count > 0
    end = min(args.start + args.count, len(plan["pairs"]))
    assert args.start < end
    selected = [tuple(pair) for pair in plan["pairs"][args.start:end]]
    name = f"frontier-vb7-c7-two-wall-residual-{args.seed}-{args.start}-{end}-check.json"
    if args.replay:
        report = read(name)
        assert report["history"] == base
        rows = {tuple(row["paired_placements"][0]): row for row in report["verified"]}
        misses = {tuple(pair[0]) for pair in report["uncovered"]}
        assert rows.keys().isdisjoint(misses) and rows.keys() | misses == set(selected)
        for key, row in rows.items():
            state, pair = by_pair[key]
            assert row["paired_placements"] == pair
            assert list(VERIFY(state, row["proof"])) == row["verification"]
        print(json.dumps({"replayed": len(rows), "uncovered": len(misses), "span": [args.start, end]}))
        return
    passed, unknown = [], []
    preference = set(PREFERRED)
    for key in selected:
        state, pair = by_pair[key]
        actions = tuple(move for wall in key if wall in preference for move in PREFERRED[wall])
        proof = ADAPT["build"](state, actions)
        if proof:
            passed.append({"paired_placements": pair, "proof": proof,
                           "verification": list(VERIFY(state, proof))})
        else:
            unknown.append(pair)
    payload = {"history": base, "span": [args.start, end], "verified": passed,
               "uncovered": unknown, "cohort_size": len(plan["pairs"])}
    commit_json(name, payload)
    print(json.dumps({"verified": len(passed), "uncovered": len(unknown), "span": [args.start, end]}))


if __name__ == "__main__":
    main()
