"""Check the protected b5 route and the stock-zero sprint after the H(c,3) blocker."""
from functools import lru_cache
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
SEAM = run_path(str(HERE / "174-verify-d6-d5-first-seam.py"))
TOOLS = run_path(str(HERE / "151-verify-seam-last-wall-transfer.py"))
ACTIONS, CELL, NAME, REPLAY, load, GRAPH, RULES = (
    SEAM[key] for key in ("ACTIONS", "CELL", "NAME", "REPLAY", "load", "GRAPH", "RULES")
)
ROUTES = TOOLS["PROBE"]["candidates"]
OUTPUT = HERE / "176-d6-hc3-b5-corridor-check.json"
APPROACH = "e5 e4 e3 d3 c3 b3 b4 b5"
EXTENSION = ["Hc3", "Ve3", "Vd4", "d6", "g3", "e6", "g4", "e5"]
PIVOT = CELL("b5")


def route_tree(reference, possible, spent, records, generate, budget=2, pivot=PIVOT,
               pawn_rank_cap=None):
    seen = set()

    @lru_cache(maxsize=None)
    def visit(tracked):
        seen.add(tracked)
        assert len(seen) <= 128
        key = "/".join(tracked)
        board = reference
        for wall in tracked:
            board = GRAPH["add_wall"](board, wall)
        defenders = possible & RULES["goal_component"](board, 1)
        assert defenders and pivot in RULES["goal_component"](board, 9)
        stock_upper = budget - spent
        assert stock_upper >= 0

        def cutters(path):
            if len(tracked) == spent:
                return []
            return sorted(wall for wall, trial in GRAPH["cut_trials"](board, GRAPH["path_edges"](path))
                          if pivot in RULES["goal_component"](trial, 9)
                          and defenders & RULES["goal_component"](trial, 1))

        if generate:
            ranked = []
            for path in ROUTES(pivot, board, 9):
                try:
                    GRAPH["verify_finish"](board, path, defenders, b_has_walls=bool(stock_upper))
                except AssertionError:
                    continue
                attacks = cutters(path)
                ranked.append((len(attacks), len(path), tuple(map(NAME, path)), attacks))
            if not ranked:
                if pawn_rank_cap is None or len(tracked) != spent or stock_upper != 0:
                    raise RuntimeError((spent, tracked))
                records[key] = {"pawn_rank_cap": pawn_rank_cap}
            else:
                _, _, path_names, attacks = min(ranked)
                records[key] = {"route": " ".join(path_names), "early_cutters": attacks}

        chosen = records[key]
        if "pawn_rank_cap" in chosen:
            assert chosen == {"pawn_rank_cap": pawn_rank_cap} and pawn_rank_cap is not None
            assert len(tracked) == spent and stock_upper == 0
            rank = TOOLS["RANK"]
            assert all(rank(pivot, q, 0, board, pawn_rank_cap) for q in sorted(defenders)), tracked
            return pawn_rank_cap
        path = GRAPH["path_cells"](chosen["route"])
        assert path[0] == pivot
        GRAPH["verify_finish"](board, path, defenders, b_has_walls=bool(stock_upper))
        attacks = cutters(path)
        assert chosen["early_cutters"] == attacks
        child_bounds = [visit(tuple(sorted((*tracked, wall)))) for wall in attacks]
        return max([2 * len(path) - 3, *child_bounds])

    bound = visit(())
    assert {"/".join(node) for node in seen} == records.keys()
    return bound


def exact_projection(state):
    """Reference graph layers by number of B wall turns, through half-turn 64."""
    closed = RULES["closed"](state[4])
    path = GRAPH["path_cells"](APPROACH)
    current = {0: {state[1]}}
    for point in path:
        nxt = {}
        for used, available in current.items():
            assert not available & ({point} | GRAPH["neighbors"](point, closed))
            nxt.setdefault(used, set()).update(
                q for b in available for q in GRAPH["neighbors"](b, closed))
            if used < state[3][1]:
                nxt.setdefault(used + 1, set()).update(available)
        current = nxt
        assert all(q[1] > 1 for layer in current.values() for q in layer)
    assert len(path) == 8 and path[-1] == PIVOT
    return current


def run(generate):
    prefix = load(SEAM["OUTPUT"].name)["prefix"] + EXTENSION
    state = REPLAY(prefix)
    assert len(prefix) == 49 and state[:4] == (CELL("e5"), CELL("g4"), 1, (3, 2))
    envelopes = SEAM["check_approach"](state, APPROACH)
    layer = exact_projection(state)
    proof, open_cases = {}, []
    saved = None if generate else load(OUTPUT.name)
    for spent in sorted(layer, reverse=True):
        records = {} if generate else saved["proofs"].get(str(spent), {}).get("records")
        if records is None:
            open_cases.append(spent)
            continue
        try:
            length = route_tree(state[4], layer[spent], spent, records, generate)
        except RuntimeError as missing:
            assert generate
            print("Route proof gap", missing, flush=True)
            open_cases.append(spent)
            continue
        proof[str(spent)] = {"records": records, "deadline": 64 + length}
    assert "2" in proof
    return {"history": prefix, "approach": APPROACH, "arrival_half_turn": 63,
            "envelopes": envelopes, "after_reply_64_by_early_spend": {
                str(k): sorted(map(NAME, v)) for k, v in layer.items()},
            "proofs": proof, "open_early_wall_counts": sorted(open_cases)}


def main():
    assert sys.flags.optimize == 0
    generate = sys.argv[1:] == ["--generate"]
    assert generate or not sys.argv[1:]
    result = run(generate)
    if generate:
        OUTPUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert result == load(OUTPUT.name)
    print("All B replies permit arrival at b5 by", result["arrival_half_turn"])
    print("Winning wall counts and deadlines",
          {k: v["deadline"] for k, v in result["proofs"].items()}, "open", result["open_early_wall_counts"])


if __name__ == "__main__":
    main()
