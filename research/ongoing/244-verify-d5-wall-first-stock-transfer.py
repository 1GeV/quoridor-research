"""Check reuse of the combined c5 envelopes for earlier wall replies."""
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
BASE = run_path(str(HERE / "200-verify-ve3-pawn-first-one-spend.py"))
GRAPH = BASE["MODEL"]
RULES, ACTIONS, REPLAY, CELL, NAME, load = (
    BASE[key] for key in ("RULES", "ACTIONS", "REPLAY", "CELL", "NAME", "load")
)
OUT = HERE / "244-d5-wall-first-stock-transfer-check.json"


def verify():
    final = load("243-d5-pawn-replies-complete-check.json")
    approach = load("215-d5-c5-pawn-approach-check.json")
    history = final["history"]
    assert history == approach["history"]
    root = REPLAY(history)
    guarded = REPLAY(history + ["Vd3"])
    reference = guarded[4]
    closed = RULES["closed"](reference)
    source = guarded[1]
    ordinary_first_steps = GRAPH["neighbors"](source, closed)
    move_layers = [{source}]
    for _ in range(6):
        move_layers.append({q for b in move_layers[-1] for q in GRAPH["neighbors"](b, closed)})
    prior_projection = [set().union(*(set(map(CELL, rows[str(k)]))
                                      for rows in approach["defender_layers"].values()))
                        for k in range(5)]
    assert set(map(NAME, ordinary_first_steps)) == approach["defender_layers"].keys()
    root_menu = ACTIONS(root)
    stage174 = load("174-d6-d5-first-seam-check.json")
    assert stage174["prefix"] == history
    path = tuple(map(CELL, stage174["approach"]))
    counts, misses = {}, {}
    for label in final["open"]:
        immediate = root_menu[label]
        start = ACTIONS(immediate).get("Vd3")
        if start is None:
            misses[label] = {"repair_unavailable": True}
            continue
        a, b, side, reserves, board = start
        assert (a, b, side, reserves) == (path[0], source, 1, (3, 3))
        assert board == GRAPH["add_wall"](reference, label)
        assert stage174["protected_approaches"][label]["arrival"] == 53
        closed_here = RULES["closed"](board)
        future = {1: {source}}
        for i, a in enumerate(path):
            before = set.union(*future.values())
            contact = before & (GRAPH["neighbors"](a, closed_here) | {a})
            if contact:
                misses[label] = {"contact_at": NAME(a), "defenders": sorted(map(NAME, contact))}
                break
            if i + 1 < len(path):
                assert GRAPH["EDGE"](a, path[i + 1]) not in closed_here
                GRAPH["check_cuts"](board, GRAPH["path_edges"](path[i:]), a, before)
            new = {}
            for spent, squares in future.items():
                new.setdefault(spent, set()).update(
                    q for p in squares for q in GRAPH["neighbors"](p, closed_here))
                if spent < 4:
                    new.setdefault(spent + 1, set()).update(squares)
            assert all(q[1] != 1 for q in set.union(*new.values()))
            future = new
        else:
            assert future.keys() == {1, 2, 3, 4}
            for spent, squares in future.items():
                assert squares <= move_layers[7 - spent]
                assert move_layers[7 - spent] == prior_projection[spent]
            counts[label] = {str(spent): len(squares) for spent, squares in future.items()}
    complete = dict(final["complete"], **{label: 91 for label in counts})
    assert complete.keys() | misses.keys() == root_menu.keys()
    return {"history": history, "ordinary_first_steps": sorted(map(NAME, ordinary_first_steps)),
            "newly_covered": counts, "complete": complete, "open": misses}


def main():
    assert sys.flags.optimize == 0
    result = verify()
    if sys.argv[1:] == ["--record"]:
        OUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert not sys.argv[1:] and load(OUT.name) == result
    print("Newly covered", len(result["newly_covered"]), "total", len(result["complete"]))
    print("Still open", result["open"])


if __name__ == "__main__":
    main()
