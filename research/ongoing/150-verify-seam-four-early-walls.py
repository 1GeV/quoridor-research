"""Cover every legal Stage 100 arrival with four early B walls."""
from functools import lru_cache
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
PRIOR = run_path(str(HERE / "149-verify-seam-early-wall-cores.py"))
GRAPH, RULES, CELL, NAME, REPLAY, START, load = (
    PRIOR[key] for key in ("GRAPH", "RULES", "CELL", "NAME", "REPLAY", "START", "load")
)
OUTPUT = HERE / "150-seam-four-early-walls-check.json"
RANK = PRIOR["GUIDE"]["RANK"]
ADAPTIVE_CAP = 23
NODE_CAP = 100


def visit_tree(reference, projected, generate, records, additional_routes=()):
    visited = set()

    @lru_cache(maxsize=None)
    def visit(tracked):
        assert len(tracked) <= 4
        key = "/".join(tracked)
        visited.add(key)
        assert len(visited) <= NODE_CAP
        board = PRIOR["board_with"](reference, tracked)
        defenders = PRIOR["projected_defenders"](board, projected)
        assert defenders and START in RULES["goal_component"](board, 9)
        if generate:
            try:
                route, cutters = PRIOR["choose_route"](board, defenders, 4, len(tracked))
            except AssertionError:
                for route in additional_routes:
                    path = GRAPH["path_cells"](route)
                    try:
                        GRAPH["verify_finish"](board, path, defenders, b_has_walls=False)
                    except AssertionError:
                        continue
                    cutters = PRIOR["legal_cut_names"](board, path, defenders, len(tracked) < 4)
                    records[key] = {"route": route, "early_cutters": list(cutters)}
                    break
                else:
                    assert len(tracked) == 4, tracked
                    records[key] = {"adaptive_pawn_cap": ADAPTIVE_CAP}
            else:
                records[key] = {"route": route, "early_cutters": list(cutters)}
        entry = records[key]
        if "adaptive_pawn_cap" in entry:
            # This is an exact layout. B used its last wall before entry.
            assert len(tracked) == 4 and entry["adaptive_pawn_cap"] == ADAPTIVE_CAP
            assert all(RANK(START, b, 0, board, ADAPTIVE_CAP) for b in defenders)
            return ADAPTIVE_CAP
        path = GRAPH["path_cells"](entry["route"])
        assert path[0] == START
        GRAPH["verify_finish"](board, path, defenders, b_has_walls=False)
        cutters = PRIOR["legal_cut_names"](board, path, defenders, len(tracked) < 4)
        assert list(cutters) == entry["early_cutters"]
        children = [visit(tuple(sorted((*tracked, wall)))) for wall in cutters]
        return max([2 * len(path) - 3, *children])

    deadline = 54 + visit(())
    assert visited == records.keys()
    return deadline


def main():
    assert sys.flags.optimize == 0
    earlier = load(PRIOR["OUTPUT"].name)
    prefix = earlier["prefix"]
    state = REPLAY(prefix)
    assert len(prefix) == 43 and state[:4] == (CELL("d5"), CELL("f4"), 1, (3, 4))
    closed = RULES["closed"](state[4])
    projected = {state[1]}
    for _ in range(2):
        projected = {q for b in projected for q in GRAPH["neighbors"](b, closed)}
    assert len(projected) == 7 and sorted(map(NAME, projected)) == earlier["cases"]["4"]["projection"]
    generate = sys.argv[1:] == ["--generate"]
    if generate:
        records = {}
    else:
        assert not sys.argv[1:]
        saved = load(OUTPUT.name)
        records = saved["policy"]
    deadline = visit_tree(state[4], projected, generate, records)
    adaptive = sorted(key for key, entry in records.items() if "adaptive_pawn_cap" in entry)
    assert len(records) == 51 and len(adaptive) == 3 and deadline == 77
    examples = {}
    for key in adaptive:
        first, second, third, fourth = key.split("/")
        history = prefix + ["e4", "d4", "f4", "d3", first, "c3",
                            second, "c4", third, "c5", fourth]
        final = REPLAY(history)
        assert len(history) == 54 and final[:4] == (START, CELL("f4"), 0, (3, 0))
        assert final[4] == PRIOR["board_with"](state[4], key.split("/"))
        examples[key] = history
    result = {"prefix": prefix, "projection": sorted(map(NAME, projected)),
              "exact_reachable_examples": examples,
              "policy": records, "adaptive_layouts": adaptive, "deadline": deadline}
    if generate:
        OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    else:
        assert saved == result
    print("All four-early-wall arrivals verified by half-turn", deadline)
    print("Reference nodes", len(records), "adaptive layouts", len(adaptive),
          "bounded pawn states", RANK.cache_info().misses)


if __name__ == "__main__":
    main()
