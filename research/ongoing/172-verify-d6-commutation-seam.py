"""Check exact d6 history permutations and the preemptive seam approach."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
PREVIOUS = run_path(str(HERE / "171-verify-d6-first-replies.py"))
ACTIONS, CELL, REPLAY, load = (PREVIOUS[key] for key in ("ACTIONS", "CELL", "REPLAY", "load"))
GRAPH, RULES = (PREVIOUS["OLD"][key] for key in ("GRAPH", "RULES"))
OUT = HERE / "172-d6-commutation-seam-check.json"


def pawn(state, destination):
    a, b, turn, stocks, board = state
    mover, other = (b, a) if turn else (a, b)
    goal = 1 if turn else 9
    assert destination[1] != goal
    if destination not in RULES["movable"](mover, other, RULES["closed"](board)):
        return None
    if turn:
        return a, destination, 0, stocks, board
    return destination, b, 1, stocks, board


def seam_record(history, menu, reference):
    first = menu["Vc4"]
    preempt = ACTIONS(first)["Vd3"]
    assert preempt[:4] == (CELL("d6"), CELL("g4"), 1, (3, 4))
    layout = preempt[4]
    assert layout == reference[4]
    path = GRAPH["path_cells"]("d6 d5 d4 d3 c3 c4 c5")
    closed = RULES["closed"](layout)
    actual_replies = ACTIONS(preempt)
    removed = [name for name in actual_replies if pawn(actual_replies[name], path[1]) is None]
    assert sorted(removed) == ["Hc5", "Hd5"]
    assert pawn(actual_replies["f4"], path[1]) == reference
    reports = {}
    for reply, child in actual_replies.items():
        if reply in removed:
            continue
        a, b, turn, stocks, trial = pawn(child, path[1])
        assert a == path[1] and turn == 1
        suffix = path[1:]
        assert GRAPH["path_edges"](suffix).isdisjoint(RULES["closed"](trial))
        # Overapproximate all branches by staying or any two-edge jump
        # through A on the reference board. This includes every diagonal
        # enabled later by deleting a straight-jump landing edge.
        defenders = {b}
        layers = []
        for point, dest in zip(suffix, suffix[1:]):
            assert point not in defenders and all(p[1] > 1 for p in defenders)
            if stocks[1]:
                GRAPH["check_cuts"](layout, GRAPH["path_edges"](suffix[suffix.index(point):]),
                                    point, defenders)
            defenders = GRAPH["project"](defenders, point, closed)
            assert dest not in defenders and all(p[1] > 1 for p in defenders)
            layers.append(sorted(PREVIOUS["OLD"]["NAME"](p) for p in defenders))
        reports[reply] = {"arrival_B_envelope": layers[-1], "B_layers": layers}
    assert len(actual_replies) == 84 and len(reports) == 82
    counterline = history + ["Vc4", "Vd3", "Hc5", "e6", "He5"]
    blocked = REPLAY(counterline)
    assert blocked[0] == CELL("e6") and blocked[2] == 0
    assert pawn(blocked, CELL("e5")) is None
    return {"A_preparation": "Vd3", "B_replies": len(actual_replies),
            "stop_d5": sorted(removed), "arrival_half_turn": 53,
            "safe_approach": reports, "exact_seam_win_after_f4": 91,
            "fixed_Hc5_bypass_counterexample": counterline}


def main():
    assert sys.flags.optimize == 0
    solution = load("170-d5-composition-check.json")
    predecessor = load("171-d6-first-replies-check.json")
    history = predecessor["history"]
    solved = REPLAY(solution["history"])
    assert solution["history"] == history + ["f4", "d5"] and len(history) == 39
    root = REPLAY(history)
    assert root[:4] == (CELL("d6"), CELL("g4"), 1, (4, 5))
    menu = ACTIONS(root)
    solved_menu = ACTIONS(solved)
    f4, d5, c5 = map(CELL, ("f4", "d5", "c5"))
    assert pawn(menu["f4"], d5) == solved
    wall_first, wall_twice = {}, {}
    waiting = Counter()
    for first, after_first in sorted(menu.items()):
        if first[0] not in "HV":
            continue
        after_d5 = pawn(after_first, d5)
        if after_d5 is None:
            waiting["d5_blocked"] += 1
            continue
        after_f4 = pawn(after_d5, f4)
        if after_f4 is None:
            waiting["f4_blocked"] += 1
            continue
        assert after_f4 == solved_menu[first]
        wall_first[first] = {"history": history + [first, "d5", "f4"],
                             "finish": solution["first_replies"][first]["deadline"]}
        if first == "Vc4":
            continue
        # Build the exact alternative menu only once for each first wall.
        reference_menu = ACTIONS(pawn(after_f4, c5))
        options = {}
        for second, child in ACTIONS(after_d5).items():
            if second[0] not in "HV":
                continue
            after_c5 = pawn(child, c5)
            if after_c5 is None:
                waiting["c5_blocked"] += 1
                continue
            same = pawn(after_c5, f4)
            if same is None:
                waiting["f4_blocked_late"] += 1
                continue
            assert reference_menu[second] == same
            stage, finish = solution["first_replies"][first]["second_replies"][second]
            options[second] = {"stage": stage, "finish": finish}
        wall_twice[first] = options
    assert len(menu) == 95
    assert sorted(wall_first) == predecessor["commuting_f4_after_W_and_d5"]
    assert len(wall_first) == 87 and len(wall_twice) == 86
    seam = load("100-d5-seam-transfer-check.json")
    reference = REPLAY(seam["history_before_A_repair"] + [seam["repair"]])
    assert solved_menu["Vc4"] == REPLAY(seam["history_before_A_repair"])
    result = {"prefix": history, "one_wall_then_f4": wall_first,
              "two_walls_then_f4": wall_twice,
              "two_wall_histories": sum(map(len, wall_twice.values())),
              "blocked_commutations": dict(waiting),
              "preemptive_seam": seam_record(history, menu, reference)}
    if sys.argv[1:] == ["--record"]:
        OUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert not sys.argv[1:] and load(OUT.name) == result
    print("Exact wins after one initial wall and f4:", len(wall_first))
    print("Exact wins after two initial walls and f4:", result["two_wall_histories"])
    print("Failed commutations:", dict(waiting))
    print("Seam approach:", len(result["preemptive_seam"]["safe_approach"]), "of 84 replies reach c5.")


if __name__ == "__main__":
    main()
