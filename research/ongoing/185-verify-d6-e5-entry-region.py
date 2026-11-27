"""Verify a uniform far-defender entry theorem for the H(c,3) corridor."""
from collections import deque
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
BASE = run_path(str(HERE / "181-verify-d6-contact-b5-partial.py"))
ACTIONS, CELL, REPLAY, load = (BASE[name] for name in ("ACTIONS", "CELL", "REPLAY", "load"))
CORRIDOR = BASE["BASE"]["PREVIOUS"]
GRAPH, NAME, RULES = (CORRIDOR[name] for name in ("GRAPH", "NAME", "RULES"))
OUT = HERE / "185-d6-e5-entry-region-check.json"


def covered_region():
    old = load("184-d6-f5-contact-composition-check.json")
    state = REPLAY(old["history"])
    e5, b5 = map(CELL, ("e5", "b5"))
    assert state[:4] == (e5, CELL("f5"), 1, (3, 2))
    board = state[4]
    closed = RULES["closed"](board)
    corridor = GRAPH["path_cells"](CORRIDOR["APPROACH"])
    first_cut = closed | {GRAPH["EDGE"](e5, corridor[1])}
    east = {e5}
    queue = deque(east)
    while queue:
        current = queue.popleft()
        for neighbor in sorted(GRAPH["neighbors"](current, first_cut) - east):
            east.add(neighbor)
            queue.append(neighbor)
    assert not east & set(corridor[1:])
    starts = east - ({e5} | GRAPH["neighbors"](e5, closed))
    assert starts
    possible = starts
    for i, point in enumerate(corridor):
        assert not possible & ({point} | GRAPH["neighbors"](point, closed))
        assert all(q[1] > 1 for q in possible)
        GRAPH["check_cuts"](board, GRAPH["path_edges"](corridor[i:]), point, possible)
        possible = GRAPH["project"](possible, point, closed)
        if i + 1 < len(corridor):
            assert corridor[i + 1] not in possible
    assert all(q[1] > 1 for q in possible)
    assert b5 not in possible

    projected = load(BASE["EXITS"]["OUT"].name)
    one = load("182-d6-contact-one-early-wall-check.json")
    two = load(BASE["OUTPUT"].name)
    assert projected["history"] == old["history"] == one["history"] == two["history"]
    layer = set(map(CELL, one["projected_defender_squares"]))
    assert possible <= layer
    assert layer == {CELL(square) for key, row in projected["at_b5_A_turn"].items()
                     if key.endswith("/0") for square in row}
    assert old["new_cases"] == old["case_count"] == 155 and not old["open"]
    with_two_spent = 64 + CORRIDOR["route_tree"](board, possible, 2, two["zero_stock_route_tree"], False)
    assert with_two_spent <= old["latest_finish"]
    return old["history"], board, starts, possible, with_two_spent, old["latest_finish"]


def compose():
    history, board, eligible, possible, two_wall_bound, latest = covered_region()
    previous = history[:-5]
    root = REPLAY(previous)
    assert len(previous) == 44 and root[:4] == (CELL("d5"), CELL("g4"), 0, (3, 2))
    assert root[4] == board
    pawn_histories = {}
    all_replies = ACTIONS(ACTIONS(root)["d6"])
    for first, first_state in sorted(all_replies.items()):
        if first[0] in "HV":
            continue
        next_root = ACTIONS(first_state)["e6"]
        for second, second_state in sorted(ACTIONS(next_root).items()):
            if second[0] in "HV":
                continue
            final = ACTIONS(second_state)["e5"]
            assert final[0] == CELL("e5") and final[2:] == (1, (3, 2), board)
            assert final[1] in eligible or final[1] == CELL("f5")
            key = f"{first}/{second}"
            pawn_histories[key] = {"history": previous + ["d6", first, "e6", second, "e5"],
                                   "B_square": NAME(final[1])}
    return {"reference_history": history, "first_east_layout_history": previous,
            "e5_B_start_region": sorted(map(NAME, eligible)),
            "b5_A_turn_superset": sorted(map(NAME, possible)),
            "pawn_pawn_histories": pawn_histories,
            "finish_from_e5_after_at_most": latest - 49,
            "two_spent_finish_from_e5_after_at_most": two_wall_bound - 49}


def main():
    assert sys.flags.optimize == 0
    result = compose()
    if sys.argv[1:] == ["--record"]:
        OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    else:
        assert not sys.argv[1:] and load(OUT.name) == result
    print("General e5 B start region", len(result["e5_B_start_region"]),
          "b5 square envelope", len(result["b5_A_turn_superset"]))
    print("Covered pawn-pawn histories", len(result["pawn_pawn_histories"]))
    print("Full deadline from e5", result["finish_from_e5_after_at_most"])


if __name__ == "__main__":
    main()

