"""Check a universal western entry after the half-turn-42 V(d,4) reply."""
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
BASE = run_path(str(HERE / "247-verify-d5-western-gateway.py"))
ACTIONS, CELL, NAME, REPLAY, GRAPH, RULES, load = (
    BASE[key] for key in ("ACTIONS", "CELL", "NAME", "REPLAY", "GRAPH", "RULES", "load")
)
OUT = HERE / "249-vd4-locked-western-entry-check.json"
INITIAL_ROUTE = "d5 d4 d3 c3"
SUFFIXES = {"without_Hc3": "c3 c4 c5", "with_Hc3": "c3 b3 b4 b5"}


def check_leg_at_replies(board, layers, path, max_extra_spends):
    """Check an ordinary route starting before a B reply at its first square."""
    closed = RULES["closed"](board)
    assert path and not closed & GRAPH["path_edges"](path)
    for index, at in enumerate(path):
        assert all(at not in candidates for candidates in layers.values())
        live = set().union(*(candidates for used, candidates in layers.items()
                             if used < max_extra_spends))
        edges = GRAPH["path_edges"](path[index:])
        if edges and live:
            GRAPH["check_cuts"](board, edges, at, live)
        layers = update_layers(board, layers, at, max_extra_spends)
        if index + 1 < len(path):
            assert all(path[index + 1] not in candidates for candidates in layers.values())
    return layers


def update_layers(board, layers, attacker, max_extra_spends):
    """Project one B turn. Pawn moves can include any open jump path."""
    closed = RULES["closed"](board)
    adjacent = GRAPH["neighbors"](attacker, closed)
    next_layers = {}
    for used, candidates in layers.items():
        for defender in candidates:
            moves = GRAPH["neighbors"](defender, closed) - {attacker}
            if defender in adjacent:
                moves |= adjacent - {defender}
            assert all(move[1] != 1 for move in moves)
            next_layers.setdefault(used, set()).update(moves)
        if used < max_extra_spends:
            next_layers.setdefault(used + 1, set()).update(candidates)
    return {used: candidates for used, candidates in next_layers.items() if candidates}


def encode(layers):
    return {str(used): sorted(map(NAME, candidates)) for used, candidates in sorted(layers.items())}


def n_lower_bound(board, defenders):
    distance = {}
    queue = []
    for cell in RULES["NEIGHBORS"]:
        if cell[1] == 1:
            distance[cell] = 0
            queue.append(cell)
    closed = RULES["closed"](board)
    for cell in queue:
        for neighbor in GRAPH["neighbors"](cell, closed):
            if neighbor not in distance:
                distance[neighbor] = distance[cell] + 1
                queue.append(neighbor)
    return min(distance[defender] for defender in defenders if defender in distance)


def verify_setup(start, placement):
    after = ACTIONS(start)[placement]
    assert after[:4] == (CELL("d5"), CELL("g4"), 1, (3, 3))
    board = after[4]
    opening = GRAPH["path_cells"](INITIAL_ROUTE)
    at_c3 = check_leg_at_replies(board, {0: {after[1]}}, opening, 3)
    assert all(CELL("d3") not in at_c3[k] for k in (1, 2, 3))
    assert all(CELL("c3") not in squares for squares in at_c3.values())
    early_cut = GRAPH["add_wall"](board, "Hc3")
    double_cut = GRAPH["add_wall"](early_cut, "Vb3")
    assert CELL("c3") not in RULES["goal_component"](double_cut, 9)
    assert CELL("c3") not in RULES["goal_component"](double_cut, 1)

    endpoints = {}
    for name, suffix in SUFFIXES.items():
        path = GRAPH["path_cells"](suffix)
        assert path[0] == opening[-1]
        reference = board if name == "without_Hc3" else early_cut
        start_layers = at_c3 if name == "without_Hc3" else {
            used: candidates for used, candidates in at_c3.items() if used > 0
        }
        closed = RULES["closed"](reference)
        first_edge = GRAPH["path_edges"](path[:2])
        assert not closed & first_edge
        first_edge_cutters = set()
        for wall, trial in GRAPH["cut_trials"](reference, first_edge):
            if path[0] in RULES["goal_component"](trial, 9):
                first_edge_cutters.add(wall)
        assert first_edge_cutters == ({"Hc3"} if name == "without_Hc3" else set())
        assert all(path[1] not in available for available in start_layers.values())
        final_layers = check_leg_at_replies(reference, start_layers, path[1:], 3)
        final_turn = 50 + 2 * (len(path) - 1)
        endpoints[name] = {"A": NAME(path[-1]), "A_to_move_after": final_turn,
                           "B_by_spends_since_setup": encode(final_layers),
                           "B_minimum_ordinary_goal_distance": {
                               str(k): n_lower_bound(reference, candidates)
                               for k, candidates in final_layers.items()
                           }}
    return {"reply_count_after_setup": len(ACTIONS(after)),
            "B_after_50_by_spends": encode(at_c3),
            "endpoints": endpoints}


def main():
    assert not sys.flags.optimize
    record = sys.argv[1:] == ["--record"]
    assert record or not sys.argv[1:]
    history = load("247-d5-western-gateway-check.json")["history"]
    assert len(history) == 41
    root = REPLAY(history)
    assert root[:4] == (CELL("d5"), CELL("g4"), 1, (4, 4))
    after_vd4 = ACTIONS(root)["Vd4"]
    result = {"history": history, "B_reply": "Vd4",
              "cases": {wall: verify_setup(after_vd4, wall) for wall in ("Hc5", "Hd5")}}
    if record:
        OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    else:
        assert result == load(OUT.name)
    for wall, case in result["cases"].items():
        print(wall, case["reply_count_after_setup"], "replies", {
            name: (info["A"], info["A_to_move_after"], info["B_minimum_ordinary_goal_distance"])
            for name, info in case["endpoints"].items()
        })


if __name__ == "__main__":
    main()
