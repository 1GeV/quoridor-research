"""Replay guarded routes at exact c7 states after two B replies."""

import argparse
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
G = run_path(str(HERE / "frontier-vb7-c6-contact-policy.py"))
LEGAL, REPLAY = G["LEGAL"], G["REPLAY"]


def read(path):
    return json.loads(path.read_text("utf-8"))


def make_frontier(mixed):
    base = read(HERE / "frontier-vb7-c8-funnel.json")["history"]
    groups = {}
    for first, after in LEGAL(REPLAY(base)).items():
        for second, arrival in LEGAL(LEGAL(after)["c7"]).items():
            wall_count = int(len(first) == 3) + int(len(second) == 3)
            if wall_count == (1 if mixed else 2):
                groups.setdefault(arrival, []).append([first, second])
    assert sum(map(len, groups.values())) == (696 if mixed else 7422)
    assert all((mixed and len(group) == 1) or
               (len(group) == 2 and group[0] == group[1][::-1])
               for group in groups.values())
    return base, sorted(groups.items(), key=lambda entry: entry[1][0])


def certify(state, projected, descend):
    proof = G["leaf"](state)
    if proof is None and projected:
        proof = G["CONTACT"]["find_leaf"](state, both_routes=True)
    if proof is None and descend:
        proof = G["pure_tail"](state, "c6")
    return proof


def main():
    assert not sys.flags.optimize
    parser = argparse.ArgumentParser()
    parser.add_argument("--start", type=int, default=0)
    parser.add_argument("--count", type=int, default=128)
    parser.add_argument("--mixed", action="store_true")
    parser.add_argument("--projected", action="store_true")
    parser.add_argument("--descend", action="store_true")
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    base, groups = make_frontier(args.mixed)
    assert args.start >= 0 and args.count > 0
    through = min(len(groups), args.start + args.count)
    assert through > args.start
    kind = "mixed" if args.mixed else "two-wall"
    name = f"frontier-vb7-c7-{kind}-{args.start}-{through}"
    if args.projected:
        name += "-projected"
    if args.descend:
        name += "-descend"
    path = HERE / (name + "-check.json")
    index = []
    uncovered = []
    if args.replay:
        data = read(path)
        assert data["history"] == base and data["total_groups"] == len(groups)
        assert data["span"] == [args.start, through]
        claims = {tuple(row["paired_placements"][0]): row for row in data["verified"]}
        assert len(claims) == len(data["verified"])
        misses = {tuple(row[0]): row for row in data["uncovered"]}
        assert len(misses) == len(data["uncovered"])
    for state, pair in groups[args.start:through]:
        if args.replay:
            if tuple(pair[0]) in misses:
                assert misses.pop(tuple(pair[0])) == pair
                continue
            row = claims.pop(tuple(pair[0]))
            assert row["paired_placements"] == pair
            assert list(G["verify"](state, row["proof"])) == row["verification"]
            index.append(row)
            continue
        proof = certify(state, args.projected, args.descend)
        if proof:
            index.append({"paired_placements": pair, "proof": proof,
                          "verification": list(G["verify"](state, proof))})
        else:
            uncovered.append(pair)
    if args.replay:
        assert not claims and not misses
    else:
        result = {"history": base, "total_groups": len(groups), "span": [args.start, through],
                  "verified": index, "uncovered": uncovered}
        out = path.with_suffix(".tmp")
        out.write_text(json.dumps(result) + "\n", encoding="utf-8")
        out.replace(path)
    print(json.dumps({"groups": through - args.start, "verified_groups": len(index),
                      "verified_histories": sum(len(row["paired_placements"]) for row in index), "census_groups": len(groups),
                      "max_win_bound_from_A": max((row["verification"][0] for row in index), default=None)}))


if __name__ == "__main__":
    main()
