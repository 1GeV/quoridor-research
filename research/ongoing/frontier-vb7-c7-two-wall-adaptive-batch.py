"""Attempt exact guarded continuations at remaining two-wall states, in batches."""
from argparse import ArgumentParser
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
ADAPT = run_path(str(HERE / "frontier-vb7-c7-two-wall-near-closure.py"))
FRONTIER = run_path(str(HERE / "frontier-vb7-c7-two-wall.py"))
VERIFY = ADAPT["GUARDS"]["verify"]


def read(name):
    return json.loads((HERE / name).read_text("utf-8"))


def main():
    assert not sys.flags.optimize
    parser = ArgumentParser()
    parser.add_argument("--start", type=int, required=True)
    parser.add_argument("--count", type=int, default=96)
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    base, groups = FRONTIER["make_frontier"](False)
    baseline = read("frontier-vb7-c7-two-wall-0-3711-projected-check.json")
    misses = {tuple(pair[0]) for pair in baseline["uncovered"]}
    pending = [(state, pair) for state, pair in groups if tuple(pair[0]) in misses]
    assert args.start >= 0 and args.count > 0
    through = min(args.start + args.count, len(pending))
    assert through > args.start
    name = f"frontier-vb7-c7-two-wall-batch-{args.start}-{through}-check.json"
    target = HERE / name
    selected = pending[args.start:through]
    if args.replay:
        report = read(name)
        assert report["history"] == base and report["span"] == [args.start, through]
        proved = {tuple(row["paired_placements"][0]): row for row in report["verified"]}
        cached = {tuple(row["paired_placements"][0]): row["source"] for row in report["reused"]}
        open_cases = {tuple(pair[0]) for pair in report["uncovered"]}
        assert len(proved) + len(cached) + len(open_cases) == len(selected)
        assert set(proved) | set(cached) | open_cases == {tuple(pair[0]) for _, pair in selected}
        cached_reports = {}
        for state, pair in selected:
            key = tuple(pair[0])
            if key in cached:
                source = cached[key]
                if source not in cached_reports:
                    cached_reports[source] = {tuple(row["paired_placements"][0]): row
                                              for row in read(source)["verified"]}
                row = cached_reports[source][key]
            elif key in proved:
                row = proved[key]
            else:
                continue
            assert row["paired_placements"] == pair
            assert list(VERIFY(state, row["proof"])) == row["verification"]
        print(json.dumps({"replayed": len(proved) + len(cached), "uncovered": len(open_cases),
                          "span": [args.start, through]}))
        return
    earlier = {}
    for filename in sorted(HERE.glob("frontier-vb7-c7-two-wall-*-check.json")):
        if "adaptive-" not in filename.name and "near-closure" not in filename.name:
            continue
        result = read(filename.name)
        assert result["history"] == base
        for row in result["verified"]:
            earlier[tuple(row["paired_placements"][0])] = filename.name
    verified, reused, uncovered = [], [], []
    for state, pair in selected:
        key = tuple(pair[0])
        if key in earlier:
            reused.append({"paired_placements": pair, "source": earlier[key]})
            continue
        proof = ADAPT["build"](state)
        if proof is None:
            uncovered.append(pair)
        else:
            verified.append({"paired_placements": pair, "proof": proof,
                             "verification": list(VERIFY(state, proof))})
    payload = {"history": base, "span": [args.start, through], "total_screen_misses": len(pending),
               "verified": verified, "reused": reused, "uncovered": uncovered}
    temp = target.with_suffix(".tmp")
    temp.write_text(json.dumps(payload) + "\n", encoding="utf-8")
    temp.replace(target)
    print(json.dumps({"verified": len(verified), "reused": len(reused),
                      "uncovered": len(uncovered), "span": [args.start, through]}))


if __name__ == "__main__":
    main()
