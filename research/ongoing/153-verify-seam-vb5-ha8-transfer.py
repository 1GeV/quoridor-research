"""Verify the three-early-wall V(b,5) family where H(a,8) is legal."""
from functools import lru_cache
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
PRIOR = run_path(str(HERE / "152-verify-seam-three-wall-transposition.py"))
GRAPH, RULES, CELL, NAME, REPLAY, load = (
    PRIOR[key] for key in ("GRAPH", "RULES", "CELL", "NAME", "REPLAY", "load")
)
CORE = PRIOR["PRIOR"]["CORE"]
PROBE = CORE["PROBE"]
START = CELL("c5")
OUTPUT = HERE / "153-seam-vb5-ha8-transfer-check.json"


def final_wall_tree(reference, layer, records, generate, pivot=START,
                    initial_walls=("Ha8", "Vb5"), wall_limit=5):
    seen = set()

    def early_cutters(board, path, defenders, tracked_count):
        if tracked_count == wall_limit:
            return ()
        cuts = GRAPH["cut_trials"](board, GRAPH["path_edges"](path))
        return tuple(sorted(wall for wall, child in cuts
                            if pivot in RULES["goal_component"](child, 9)
                            and defenders & RULES["goal_component"](child, 1)))

    @lru_cache(maxsize=None)
    def visit(tracked):
        assert len(initial_walls) <= len(tracked) <= wall_limit
        assert len(seen) < 30
        key = "/".join(tracked)
        seen.add(key)
        board = CORE["board_with"](reference, tracked)
        defenders = CORE["projected_defenders"](board, layer)
        assert defenders and pivot in RULES["goal_component"](board, 9)
        if generate:
            candidates = []
            for route in PROBE["candidates"](pivot, board, 12 if pivot != START else 10):
                try:
                    GRAPH["verify_finish"](board, route, defenders, b_has_walls=False)
                except AssertionError:
                    continue
                cutters = early_cutters(board, route, defenders, len(tracked))
                candidates.append((len(cutters), len(route), cutters, tuple(map(NAME, route))))
            _, _, cutters, route = min(candidates)
            records[key] = {"route": " ".join(route), "cutters": list(cutters)}
        plan = records[key]
        path = GRAPH["path_cells"](plan["route"])
        assert path[0] == pivot
        GRAPH["verify_finish"](board, path, defenders, b_has_walls=False)
        cutters = early_cutters(board, path, defenders, len(tracked))
        assert list(cutters) == plan["cutters"]
        return max([2 * len(path) - 3, *(visit(tuple(sorted((*tracked, wall)))) for wall in cutters)])

    bound = visit(tuple(sorted(initial_walls)))
    assert seen == records.keys()
    return 56 + bound


def main():
    assert sys.flags.optimize == 0
    data = load(PRIOR["OUTPUT"].name)
    audit = load("113-seam-two-wall-pawn-transfer-check.json")
    carried = load("123-seam-ha8-two-wall-win-check.json")
    assert data["prefix"] == audit["prefix"] == carried["prefix"]
    assert carried["summary"]["layouts"] == 73
    assert 54 + carried["summary"]["wall_branch_bound_from_turn_54"] == 77
    pairs = {next(wall for wall in row["walls"] if wall != "Vb5"): row["first_A_start"]
             for row in audit["layout_audit"] if "Vb5" in row["walls"]}
    excluded = {wall for wall, method in pairs.items() if method != "Ha8"}
    assert excluded == {"Ha7", "Ha8", "Hb8", "Va7", "Va8"}

    def compatible(first, second):
        return RULES["compatible"](GRAPH["WALL"](first), (GRAPH["WALL"](second),))

    assert not compatible("Hb8", "Ha8") and not compatible("Va8", "Ha8")
    assert not compatible("Va7", "Ha7")

    start = REPLAY(data["prefix"])
    closed = RULES["closed"](start[4])
    walks = [{start[1]}]
    for _ in range(4):
        walks.append({q for b in walks[-1] for q in GRAPH["neighbors"](b, closed)})
    assert not walks[3] & ({START} | GRAPH["neighbors"](START, closed))
    assert sorted(map(NAME, walks[4])) == data["four_move_B_projection"]

    generate = sys.argv[1:] == ["--generate"]
    if generate:
        records = {}
    else:
        assert not sys.argv[1:]
        saved = load(OUTPUT.name)
        records = saved["last_wall_nodes"]
    wall_deadline = final_wall_tree(start[4], walks[3], records, generate)
    result = {"prefix": data["prefix"], "last_wall_nodes": records,
              "pawn_reply_deadline": 77, "last_wall_reply_deadline": wall_deadline,
              "deadline": max(77, wall_deadline)}
    if generate:
        OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    else:
        assert saved == result
    print("V(b,5) with legal H(a,8) verified by half-turn", result["deadline"])
    print("Last-wall reference nodes", len(records), "deadline", wall_deadline)


if __name__ == "__main__":
    main()
