"""Replay the pawn replies to H(f,2) in the five slow third-roof layouts."""
import argparse
from collections import Counter
import json
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
S72 = run_path(str(HERE / "72-verify-all-second-lower.py"))
S71 = S72["s"]
H, V = S72["H"], S72["V"]
legal, pawns = S72["legal"], S72["pawns"]
candidates = (*S72["palette"], H(8, 2), V(5, 3), V(6, 3))


def run(make=False):
    path = HERE / "73-slow-entry-pawn-certificate.json"
    certificate = [] if make else json.loads(path.read_text(encoding="utf-8-sig"))
    counts = Counter()
    a, initial_b, root = S71["S61"]["entry"]()
    entries = S71["upper_entries"]
    assert set(entries) <= set(S71["S61"]["upper_replies"](a, initial_b, root))
    index = 0
    for entry in entries:
        floor = 7 if entry[0] == "H" else 6
        layout = (*root, entry)
        assert legal(H(6, 2), layout, (a, initial_b))
        layout = (*layout, H(6, 2))
        destinations = pawns(a, initial_b, layout)
        assert [S72["name"](b) for b in destinations] == ["c3", "d4", "e3"]
        for b in destinations:
            square = S72["name"](b)
            assert legal(V(1, 3), layout, (a, b))
            post = (*layout, V(1, 3))
            if make:
                row = {"entry": entry, "B": square, "plans": S72["prepare"](
                    a, b, post, floor, candidates=candidates)}
                certificate.append(row)
            else:
                row = certificate[index]
                assert (tuple(row["entry"]), row["B"]) == (entry, square)
            index += 1
            starts = S72["collect"](a, b, post, floor, row["plans"], counts)
            if square == "e3":
                assert all("last" in plan for plan in row["plans"].values())
            order = sorted(starts.items())
            if make:
                row["sprints"] = [S71["generate"](a, floor, l, bs) for l, bs in order]
            for (l, bs), sprint in zip(order, row["sprints"], strict=True):
                counts["sprint_nodes"] += S71["replay"](a, floor, l, bs, sprint)
            counts["models"] += len(starts)
    assert index == len(certificate) == 15
    if make:
        path.write_text(json.dumps(certificate, separators=(",", ":")), encoding="utf-8")
    return {"entries": index, **counts, "latest_finish": 43, "e3_latest_finish": 41}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--generate", action="store_true")
    print(json.dumps(run(parser.parse_args().generate), indent=2))
