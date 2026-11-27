"""Compose the e5/g4 certificate at the one-early-wall b5 arrival."""
from functools import lru_cache
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
ZERO = run_path(str(HERE / "177-verify-d6-hc3-zero-early-walls.py"))
CORRIDOR = ZERO["PREVIOUS"]
ACTIONS, CELL, NAME, REPLAY, load, GRAPH, RULES = (
    CORRIDOR[key] for key in ("ACTIONS", "CELL", "NAME", "REPLAY", "load", "GRAPH", "RULES")
)
OUTPUT = HERE / "178-d6-hc3-corridor-composition-check.json"
B5, B6 = map(CELL, ("b5", "b6"))


def all_double_wall_routes(reference, possible, records, generate, rank_limit=None):
    seen = set()

    @lru_cache(maxsize=None)
    def visit(walls):
        seen.add(walls)
        assert len(seen) <= 100
        key = "/".join(walls)
        board = reference
        for wall in walls:
            board = GRAPH["add_wall"](board, wall)
        defenders = possible & RULES["goal_component"](board, 1)
        assert defenders and B6 in RULES["goal_component"](board, 9)

        def route_cutters(path):
            if len(walls) == 2:
                return ()
            return tuple(sorted(
                wall for wall, trial in GRAPH["cut_trials"](board, GRAPH["path_edges"](path))
                if B6 in RULES["goal_component"](trial, 9)
                and defenders & RULES["goal_component"](trial, 1)
            ))

        if generate:
            options = []
            for path in CORRIDOR["ROUTES"](B6, board, 9):
                try:
                    GRAPH["verify_finish"](board, path, defenders, b_has_walls=False)
                except AssertionError:
                    continue
                attacks = route_cutters(path)
                options.append((len(attacks), len(path), tuple(map(NAME, path)), attacks))
            if options:
                _, _, path_names, attacks = min(options)
                records[key] = {"route": " ".join(path_names), "early_cutters": list(attacks)}
            else:
                assert len(walls) == 2 and rank_limit is not None, walls
                records[key] = {"pawn_rank_limit": rank_limit}
        entry = records[key]
        if "pawn_rank_limit" in entry:
            assert entry == {"pawn_rank_limit": rank_limit}
            assert len(walls) == 2 and rank_limit is not None
            rank = CORRIDOR["TOOLS"]["RANK"]
            assert all(rank(B6, b, 0, board, rank_limit) for b in sorted(defenders)), walls
            return rank_limit
        path = GRAPH["path_cells"](entry["route"])
        assert path[0] == B6
        GRAPH["verify_finish"](board, path, defenders, b_has_walls=False)
        cutters = route_cutters(path)
        assert list(cutters) == entry["early_cutters"]
        children = [visit(tuple(sorted((*walls, wall)))) for wall in cutters]
        return max([2 * len(path) - 3, *children])

    bound = visit(())
    assert {"/".join(walls) for walls in seen} == records.keys()
    return bound


def compose(generate):
    approach = load(CORRIDOR["OUTPUT"].name)
    zero = load(ZERO["OUTPUT"].name)
    history = approach["history"]
    assert history == zero["history"]
    state = REPLAY(history)
    assert len(history) == 49 and state[:4] == (CELL("e5"), CELL("g4"), 1, (3, 2))
    old_layers = CORRIDOR["exact_projection"](state)
    for spent, squares in old_layers.items():
        assert sorted(map(NAME, squares)) == approach["after_reply_64_by_early_spend"][str(spent)]
    assert set(zero["policies"]) == set(map(NAME, old_layers[0]))
    reference = state[4]
    closed = RULES["closed"](reference)
    assert GRAPH["EDGE"](B5, B6) not in closed
    GRAPH["check_cuts"](reference, GRAPH["path_edges"]((B5, B6)), B5, old_layers[1])
    assert not old_layers[1] & ({B5, B6} | GRAPH["neighbors"](B6, closed))
    pawn_targets = {target for b in old_layers[1] for target in GRAPH["neighbors"](b, closed)}
    assert pawn_targets <= old_layers[0]

    # The actual history after one early wall W is A:b6, B:pawn to q.
    # Replay the reference case at that same q with no early wall, A:b6, B:W.
    # For every W/q combination surviving both routes, compare the final states.
    transfers = 0
    for q in sorted(pawn_targets):
        root = B5, q, 0, (3, 2), reference
        child = ACTIONS(root)["b6"]
        assert zero["policies"][NAME(q)]["action"] == "b6"
        for wall, next_state in ACTIONS(child).items():
            if wall[0] not in "HV":
                continue
            layout = GRAPH["add_wall"](reference, wall)
            assert next_state == (B6, q, 0, (3, 1), layout)
            assert wall in zero["policies"][NAME(q)]["replies"]
            transfers += 1

    saved = None if generate else load(OUTPUT.name)
    records = {} if generate else saved["last_wall_records"]
    wall_finish = 66 + all_double_wall_routes(reference, old_layers[1], records, generate)
    earlier = {0: zero["deadline"], 1: max(zero["deadline"], wall_finish),
               2: approach["proofs"]["2"]["deadline"]}
    return {"history": history, "by_early_spent_wall_count": {str(k): v for k, v in earlier.items()},
            "pawn_transpositions": transfers, "last_wall_records": records,
            "last_wall_deadline": wall_finish, "latest_finish": max(earlier.values())}


def main():
    assert sys.flags.optimize == 0
    generate = sys.argv[1:] == ["--generate"]
    assert generate or not sys.argv[1:]
    result = compose(generate)
    if generate:
        OUTPUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert load(OUTPUT.name) == result
    print("Full e5/g4 win by half-turn", result["latest_finish"], "for early counts",
          result["by_early_spent_wall_count"])
    print("One-wall pawn transfers", result["pawn_transpositions"],
          "last-wall route nodes", len(result["last_wall_records"]))


if __name__ == "__main__":
    main()
