"""Verify universal zero-stock transfer after the final wall at b5 or c6."""
from functools import lru_cache
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
PRIOR = run_path(str(HERE / "150-verify-seam-four-early-walls.py"))
CORE = PRIOR["PRIOR"]
GRAPH, RULES, CELL, NAME, REPLAY, load = (
    CORE[key] for key in ("GRAPH", "RULES", "CELL", "NAME", "REPLAY", "load")
)
PROBE = CORE["PROBE"]
RANK = PRIOR["RANK"]
OUTPUT = HERE / "151-seam-last-wall-transfer-check.json"
PAWN_CAP = 25
RANK_STATE_CAP = 650000


def route_cuts(pivot, board, defenders, path, tracked_count):
    if tracked_count == 4:
        return ()
    return tuple(sorted(wall for wall, trial in GRAPH["cut_trials"](board, GRAPH["path_edges"](path))
                        if pivot in RULES["goal_component"](trial, 9)
                        and defenders & RULES["goal_component"](trial, 1)))


def generate_entry(pivot, board, defenders, tracked_count):
    candidates = []
    for path in PROBE["candidates"](pivot, board, 10):
        try:
            GRAPH["verify_finish"](board, path, defenders, b_has_walls=False)
        except AssertionError:
            continue
        cuts = route_cuts(pivot, board, defenders, path, tracked_count)
        candidates.append((len(cuts), len(path), cuts, tuple(map(NAME, path))))
    if not candidates:
        assert tracked_count in (3, 4)
        return {"pawn_rank_bound": PAWN_CAP}
    _, _, cutters, named_path = min(candidates)
    return {"route": " ".join(named_path), "early_cutters": list(cutters)}


def solve_pawn_leaves(pivot, board, layer, tracked_count):
    completions = (board,) if tracked_count == 4 else tuple(
        trial for _, trial in RULES["wall_layouts"](board))
    layouts = squares = 0
    for trial in completions:
        defenders = CORE["projected_defenders"](trial, layer)
        if pivot not in RULES["goal_component"](trial, 9) or not defenders:
            continue
        layouts += 1
        squares += len(defenders)
        assert all(RANK(pivot, b, 0, trial, PAWN_CAP) for b in sorted(defenders))
        assert RANK.cache_info().misses <= RANK_STATE_CAP
    assert layouts > 0
    return layouts, squares


def verify(pivot, reference, layer, records, generate):
    seen = set()
    rank_cases = {}

    @lru_cache(maxsize=None)
    def verify_node(tracked):
        key = "/".join(tracked)
        assert len(tracked) <= 4
        seen.add(key)
        assert len(seen) <= 80
        board = CORE["board_with"](reference, tracked)
        defenders = CORE["projected_defenders"](board, layer)
        assert defenders and pivot in RULES["goal_component"](board, 9)
        if generate:
            records[key] = generate_entry(pivot, board, defenders, len(tracked))
        plan = records[key]
        if "pawn_rank_bound" in plan:
            assert len(tracked) >= 3 and plan["pawn_rank_bound"] == PAWN_CAP
            layouts, squares = solve_pawn_leaves(pivot, board, layer, len(tracked))
            rank_cases[key] = {"layouts": layouts, "layout_and_square_pairs": squares}
            return PAWN_CAP
        route = GRAPH["path_cells"](plan["route"])
        assert route[0] == pivot
        GRAPH["verify_finish"](board, route, defenders, b_has_walls=False)
        cutters = route_cuts(pivot, board, defenders, route, len(tracked))
        assert list(cutters) == plan["early_cutters"]
        bounds = [verify_node(tuple(sorted((*tracked, wall)))) for wall in cutters]
        return max([2 * len(route) - 3, *bounds])

    deadline = 56 + verify_node(())
    assert seen == records.keys()
    return {"nodes": records, "pawn_rank_cases": rank_cases, "deadline": deadline}


def main():
    assert sys.flags.optimize == 0
    prefix = load(PRIOR["OUTPUT"].name)["prefix"]
    state = REPLAY(prefix)
    assert len(prefix) == 43 and state[:4] == (CELL("d5"), CELL("f4"), 1, (3, 4))
    reference = state[4]
    closed = RULES["closed"](reference)
    layer = {state[1]}
    for _ in range(3):
        layer = {q for b in layer for q in GRAPH["neighbors"](b, closed)}
    assert len(layer) == 11 and all(b[1] > 1 for b in layer)
    generate = sys.argv[1:] == ["--generate"]
    if not generate:
        assert not sys.argv[1:]
        saved = load(OUTPUT.name)
    families = {}
    for name in ("b5", "c6"):
        records = {} if generate else saved["families"][name]["nodes"]
        families[name] = verify(CELL(name), reference, layer, records, generate)
    assert all(result["deadline"] == 81 for result in families.values())
    result = {"prefix": prefix, "projection": sorted(map(NAME, layer)), "families": families,
              "pawn_recurrence_states": RANK.cache_info().misses}
    if generate:
        OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    else:
        assert saved == result
    print("Both pivots win by half-turn 81 after the final wall.")
    print("Reference nodes", [len(proof["nodes"]) for proof in families.values()])
    print("Exact rank completions", [sum(row["layouts"] for row in proof["pawn_rank_cases"].values())
                                     for proof in families.values()])
    print("Bounded pawn recurrence states", RANK.cache_info().misses)


if __name__ == "__main__":
    main()
