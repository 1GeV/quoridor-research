"""Complete both west guards from a compatible far arrival with one B wall."""
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
BASE = run_path(str(HERE / "221-verify-d5-far-guard-pair.py"))
SPENT = run_path(str(HERE / "150-verify-seam-four-early-walls.py"))
GRAPH, RULES, CELL, NAME, REPLAY, load = (
    BASE[key] for key in ("GRAPH", "RULES", "CELL", "NAME", "REPLAY", "load")
)
OUT = HERE / "222-d5-far-two-guard-completion-check.json"


def verify(saved=None, start_labels=None):
    old = load(BASE["OUT"].name)
    history = old["history"]
    reference = REPLAY(history + ["g5", "Vd3"])[4]
    starts = old["start_squares"] if start_labels is None else start_labels
    start = set(map(CELL, starts))
    closed = RULES["closed"](reference)
    c5 = CELL("c5")
    envelopes = [start]
    for _ in range(2):
        near = GRAPH["neighbors"](c5, closed)
        assert envelopes[-1].isdisjoint(near | {c5})
        envelopes.append({q for b in envelopes[-1] for q in GRAPH["neighbors"](b, closed)})
        assert all(q[1] != 1 and q != c5 for q in envelopes[-1])
    union = set.union(*envelopes)
    guards = ("Ha7", "Hb8")
    for guard in guards:
        # No ordinary defender step taken before the second guard can use
        # either of the edges that this guard deletes.
        guard_edges = RULES["rules"]["EDGES"][GRAPH["WALL"](guard)]
        assert {point for edge in guard_edges for point in edge}.isdisjoint(union)
    paired = reference
    for guard in guards:
        paired = GRAPH["add_wall"](paired, guard)
    paths = {}
    for included, absent, _, route in GRAPH["CASES"]:
        board = paired
        for wall in included:
            board = GRAPH["add_wall"](board, wall)
        path = GRAPH["path_cells"](route)
        assert path[0] == c5
        assert not RULES["closed"](board) & GRAPH["path_edges"](path)
        GRAPH["check_cuts"](board, GRAPH["path_edges"](path), c5, union, absent)
        GRAPH["verify_finish"](board, path, union, b_has_walls=True)
        paths["/".join(included)] = 2 * len(path) - 3

    last_wall = {}
    for guard in guards:
        tree = {} if saved is None else saved["last_wall"][guard]["tree"]
        deadline = None
        if saved is None or tree:
            try:
                deadline = 2 + SPENT["visit_tree"](
                    GRAPH["add_wall"](reference, guard), start, saved is None, tree,
                    additional_routes=tuple(case[3] for case in GRAPH["CASES"]))
            except (AssertionError, RuntimeError) as error:
                assert saved is None
                print("Spent-wall route gap", guard, str(error), flush=True)
                tree = {}
        last_wall[guard] = {"tree": tree, "deadline": deadline}
    results = [58 + max(paths.values())]
    results.extend(row["deadline"] for row in last_wall.values() if row["deadline"] is not None)
    return {"history": history,
            "defender_layers": [sorted(map(NAME, row)) for row in envelopes],
            "guard_pair_route_ranks": paths, "last_wall": last_wall,
            "complete_deadline": max(results) if all(row["deadline"] for row in last_wall.values()) else None}


def main():
    assert sys.flags.optimize == 0
    record = sys.argv[1:] == ["--record"]
    assert record or not sys.argv[1:]
    saved = None if record else load(OUT.name)
    result = verify(saved)
    if record:
        OUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert result == saved
    print("Guard policy deadline", result["complete_deadline"],
          "last wall cases", {g: t["deadline"] for g,t in result["last_wall"].items()})


if __name__ == "__main__":
    main()
