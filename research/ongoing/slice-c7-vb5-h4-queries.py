"""Generate exact post-Vc5 states for B at h4 after a Vb5 two-wall order."""
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
G = run_path(str(HERE / "frontier-vb7-c6-pawn-neighbors.py"))
LEGAL, REPLAY = G["LEGAL"], G["REPLAY"]
NAMES = G["GUARDS"]["CONTACT"]["G"]["NAME"]


def wall_label(slot):
    return slot[0] + NAMES(slot[1:])


def rebuild():
    prefix = json.loads((HERE / "frontier-vb7-c8-funnel.json").read_text("utf-8"))["history"]
    # This legal reference fixes the board and reserve. Queries may use
    # different pawn coordinates and must independently replay their own histories.
    history = [*prefix, "Vb5", "c7", "h3", "Vc5"]
    reference = REPLAY(history)
    assert tuple(map(NAMES, reference[:2])) == ("c7", "h3")
    assert reference[2:4] == (1, (3, 4))
    reference_walls = set(reference[4])
    first_states = LEGAL(REPLAY(prefix))
    arrivals = {}
    for first, child in first_states.items():
        if len(first) != 3:
            continue
        choices = LEGAL(LEGAL(child)["c7"])
        for second, arrival in choices.items():
            if len(second) != 3 or "Vb5" not in (first, second):
                continue
            pair = tuple(sorted((first, second)))
            replies = LEGAL(arrival)
            if "Vc5" not in replies:
                continue
            after = replies["Vc5"]
            assert after[:4] == (reference[0], G["GUARDS"]["CELL"]("h4"), 1, (3, 3))
            walls = set(after[4])
            added = walls - reference_walls
            assert reference_walls <= walls and len(added) == 1
            label = wall_label(added.pop())
            assert label in pair and label != "Vb5"
            replayed = arrivals.setdefault(label, {"position": ["c7", "h4", "B"],
                                                    "added": [label], "reply_orders": []})
            replayed["reply_orders"].append([first, second])
    assert arrivals and all(len(row["reply_orders"]) == 2
                            and row["reply_orders"][0] == row["reply_orders"][1][::-1]
                            for row in arrivals.values())
    return history, sorted(map(wall_label, reference_walls)), [arrivals[key] for key in sorted(arrivals)]


def main():
    assert not sys.flags.optimize
    history, walls, queries = rebuild()
    seed = [{"name": "Two-wall Vb5 descendants after A:Vc5", "history": history,
             "position": ["c7", "h3", "B"], "actualStock": [3, 4]}]
    content = {"base": walls, "queries": queries}
    for name, data in (("slice-c7-vb5-h4-seed.json", seed), ("slice-c7-vb5-h4-queries.json", content)):
        (HERE / name).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"distinct_queries": len(queries), "ordered_histories": 2 * len(queries)}))


if __name__ == "__main__":
    main()
