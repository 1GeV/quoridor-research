"""Generate exact query positions sharing the reference c4 board."""
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
CONTACT = run_path(str(HERE / "frontier-vb7-c4-after-double-cut.py"))
LEGAL = CONTACT["LEGAL"]
REPLAY = CONTACT["REPLAY"]
NAME = CONTACT["NAME"]


def main():
    assert not sys.flags.optimize
    history, arrivals, ordered_replies, _ = CONTACT["rebuild"]()
    base = set(REPLAY(history)[4])
    expected = {"family": 3306, "reply_pairs": 6603}
    assert expected == {"family": len(arrivals), "reply_pairs": ordered_replies}
    queries = []
    for state, replies in arrivals.items():
        a, b, turn, stock, walls = state
        assert turn == 1 and NAME(a) == "c4"
        added = set(walls) - base
        assert base <= set(walls) and len(added) == 4 - stock[1] and stock[0] == 3
        keys = sorted(orientation + NAME((file, rank)) for orientation, file, rank in added)
        queries.append({"position": [NAME(a), NAME(b), "B"], "added": keys, "replies": replies})
    assert len({(tuple(q["position"]), tuple(q["added"])) for q in queries}) == len(queries)
    result = {
        **expected,
        "base": sorted(orientation + NAME((file, rank)) for orientation, file, rank in base),
        "queries": queries,
    }
    (HERE / "slice-c4-family-queries.json").write_text(json.dumps(result) + "\n", encoding="utf-8")
    print(json.dumps(expected))


if __name__ == "__main__":
    main()
