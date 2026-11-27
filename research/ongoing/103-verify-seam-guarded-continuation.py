"""Verify the Stage 103 guarded seam continuation. Run with assertions enabled."""
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
SEAM = run_path(str(HERE / "100-verify-d5-seam-transfer.py"))
RULES = SEAM["RULES"]
REPLAY, CELL, NAME, EDGE = (SEAM[key] for key in ("REPLAY", "CELL", "NAME", "EDGE"))
NEIGHBORS = SEAM["NEIGHBORS"]
WALL = RULES["parse_wall"]
EDGES = RULES["rules"]["EDGES"]

APPROACH = "d5 d4 d3 c3 c4 c5"
CASES = (
    ((), ("Hc5",), (2, 3, 4), "c5 c6 c7 c8 b8 a8 a9"),
    (("Hc5",), ("Vb4", "Vb5"), (2, 3), "c5 b5 b6 b7 c7 c8 b8 a8 a9"),
    (("Hc5", "Vb4"), (), (2,), "c5 c4 c3 b3 b4 b5 b6 b7 c7 c8 b8 a8 a9"),
    (("Hc5", "Vb5"), (), (2,), "c5 c4 b4 b5 b6 b7 c7 c8 b8 a8 a9"),
)


def path_cells(route):
    return tuple(map(CELL, route.split()))


def path_edges(path):
    edges = frozenset(EDGE(a, b) for a, b in zip(path, path[1:]))
    assert all(b in NEIGHBORS[a] for a, b in zip(path, path[1:]))
    return edges


def add_wall(layout, label):
    slot = WALL(label)
    assert RULES["compatible"](slot, layout)
    return tuple(sorted((*layout, slot), key=RULES["wall_index"]))


def cut_trials(layout, edges):
    for slot, trial in RULES["wall_layouts"](layout):
        if EDGES[slot] & edges:
            yield slot[0] + NAME(slot[1:]), trial


def check_cuts(layout, edges, a, defenders, excluded=()):
    results = {}
    for name, trial in cut_trials(layout, edges):
        if name in excluded:
            continue
        loses_a = a not in RULES["goal_component"](trial, 9)
        loses_all_b = not defenders & RULES["goal_component"](trial, 1)
        assert loses_a or loses_all_b, (a, name, sorted(defenders))
        results[name] = [loses_a, loses_all_b]
    return results


def neighbors(square, closed):
    return {q for q in NEIGHBORS[square] if EDGE(square, q) not in closed}


def project(defenders, a, closed):
    """Include stays and all open two-edge jump paths through A."""
    near_a = neighbors(a, closed)
    next_defenders = set(defenders)
    for b in defenders:
        next_defenders.update(neighbors(b, closed) - {a})
        if b in near_a:
            next_defenders.update(near_a - {b})
    return next_defenders


def verify_finish(layout, path, defenders, b_has_walls):
    """Verify the future turns on a reference layout with possible hidden deletions."""
    closed = RULES["closed"](layout)
    assert path[-1][1] == 9
    layers = []
    for i, (a, dest) in enumerate(zip(path, path[1:])):
        assert EDGE(a, dest) not in closed
        assert {a, dest}.isdisjoint(defenders) and all(b[1] > 1 for b in defenders)
        if dest[1] == 9:
            assert i == len(path) - 2
            break
        cuts = check_cuts(layout, path_edges(path[i + 1:]), dest, defenders) if b_has_walls else {}
        defenders = project(defenders, dest, closed)
        layers.append({"A_after": NAME(dest), "cuts": cuts, "B_after": sorted(map(NAME, defenders))})
    return layers


def main():
    assert not sys.flags.optimize
    base_stage = SEAM["AUDIT"]["BASE"]
    prefix = base_stage["LOAD"]("99-d5-seam-check.json")["history"] + ["Vc4", "Vd3"]
    after_repair = REPLAY(prefix)
    assert len(prefix) == 43
    assert after_repair[:4] == (CELL("d5"), CELL("f4"), 1, (3, 4))
    layout = after_repair[4]
    closed = RULES["closed"](layout)
    approach = path_cells(APPROACH)
    assert not closed & path_edges(approach)

    # Establish the approach through turn 53 and absence of contact before
    # each of the six B replies using only the original reference graph.
    before = {after_repair[1]}
    approach_report = []
    for i, (a, dest) in enumerate(zip(approach, approach[1:])):
        assert a not in before and not before & neighbors(a, closed)
        cuts = check_cuts(layout, path_edges(approach[i:]), a, before)
        before = project(before, a, closed)
        assert dest not in before and all(b[1] > 1 for b in before)
        approach_report.append({"A_move": [NAME(a), NAME(dest)], "cuts": cuts,
                                "B_after": sorted(map(NAME, before))})
    assert approach[-1] not in before and not before & neighbors(approach[-1], closed)
    assert all(b[1] > 1 for b in project(before, approach[-1], closed))

    walks = [{after_repair[1]}]
    for _ in range(4):
        walks.append({q for b in walks[-1] for q in neighbors(b, closed)})
    guarded = add_wall(add_wall(layout, "Ha7"), "Hb8")

    reports = []
    for included, excluded, counts, route in CASES:
        reference = guarded
        for wall in included:
            reference = add_wall(reference, wall)
        path = path_cells(route)
        assert not RULES["closed"](reference) & path_edges(path)
        rows = {}
        for count in counts:
            defenders = walks[count]
            # Any already-present hidden route cutter would contradict
            # current goal connectivity on at least one pawn in this layer.
            initial_cuts = check_cuts(reference, path_edges(path), path[0], defenders, excluded)
            future = verify_finish(reference, path, defenders, b_has_walls=(count > 2))
            rows[count] = {"B_squares": sorted(map(NAME, defenders)),
                           "initial_cuts": initial_cuts, "future": future}
        reports.append({"extra_walls_in_reference": included, "route": route,
                        "absent_walls": excluded, "bound_from_A_turn": 2 * len(path) - 3,
                        "cases_by_B_pawn_moves": rows})
    assert [report["bound_from_A_turn"] for report in reports] == [11, 15, 23, 19]
    assert sum(len(row["B_squares"]) for report in reports
               for row in report["cases_by_B_pawn_moves"].values()) == 65

    examples = {}
    for name, final_reply in (("no extra wall", "f4"), ("wall only", "g4"),
                              ("lower detour", "Vb4"), ("upper detour", "Vb5")):
        if name == "no extra wall":
            suffix = ["Ha7", "d4", "Hb8", "d3", "e4", "c3", "f4", "c4", "e4", "c5", "f4"]
        else:
            suffix = ["Ha7", "d4", "Hb8", "d3", "Hc5", "c3", "e4", "c4", "f4", "c5", final_reply]
        end = REPLAY(prefix + suffix)
        assert end[0] == CELL("c5") and end[2] == 0
        examples[name] = {"history": prefix + suffix, "B": NAME(end[1]), "stocks": end[3]}
    assert [examples[name]["stocks"][1] for name in examples] == [2, 1, 0, 0]
    result = {"prefix": prefix, "approach": approach_report,
              "B_squares_before_reply_54": sorted(map(NAME, before)),
              "cases": reports, "examples": examples, "latest_winning_half_turn": 77}
    out = HERE / "103-seam-guarded-continuation-check.json"
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print("Verified four guarded routes across 65 stock-and-square cases. Latest finish: half-turn 77.")


if __name__ == "__main__":
    main()

