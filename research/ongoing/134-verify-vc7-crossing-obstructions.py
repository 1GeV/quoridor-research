"""Classify the immediate west-crossing obstructions after the Stage 132 approach."""
from itertools import permutations, product
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
LOWER = run_path(str(HERE / "132-verify-vc7-d6-lower-fork.py"))
RULES, GRAPH, CELL, REPLAY = (LOWER[key] for key in ("RULES", "GRAPH", "CELL", "REPLAY"))
NAME, ACTIONS, PAWNS = (LOWER[key] for key in ("NAME", "ACTIONS", "pawn_moves"))
WALL_EDGES = RULES["rules"]["EDGES"]
OUT = HERE / "134-vc7-crossing-obstructions-check.json"


def wall_name(slot):
    return slot[0] + NAME(slot[1:])


def cutters(layout, source, target):
    edge = GRAPH["EDGE"](CELL(source), CELL(target))
    assert edge not in RULES["closed"](layout)
    return sorted(wall_name(slot) for slot, _ in RULES["wall_layouts"](layout)
                  if edge in WALL_EDGES[slot])


def crossing_geometry(layout):
    front = {
        "b4": cutters(layout, "c4", "b4"),
        "c3": cutters(layout, "c4", "c3"),
        "c5": cutters(layout, "c4", "c5"),
    }
    assert front == {"b4": ["Vb3", "Vb4"], "c3": ["Hb3", "Hc3"], "c5": ["Hb4", "Hc4"]}
    assert set(front["b4"]).isdisjoint(front["c3"] + front["c5"])
    assert set(front["c3"]).isdisjoint(front["c5"])
    table = []
    for trio in product(*front.values()):
        trial = layout
        for wall in trio:
            if not RULES["compatible"](GRAPH["WALL"](wall), trial):
                table.append({"walls": trio, "compatible": False})
                break
            trial = GRAPH["add_wall"](trial, wall)
        else:
            a_safe = CELL("d4") in RULES["goal_component"](trial, 9)
            b_safe = CELL("c4") in RULES["goal_component"](trial, 1)
            table.append({"walls": trio, "compatible": True, "route_A": a_safe, "route_B": b_safe})
    feasible = [row["walls"] for row in table if row.get("route_A") and row.get("route_B")]
    assert feasible == [("Vb4", "Hc3", "Hc4")]
    return table, feasible[0]


def main():
    assert not sys.flags.optimize
    audit = json.loads(LOWER["OUT"].read_text(encoding="utf-8"))
    prefix = audit["prefix_through_cut"] + ["Vd5"]
    setup = REPLAY(prefix)
    assert setup[:4] == (CELL("d6"), CELL("c4"), 1, (3, 4))
    layout = setup[4]
    table, obstruction = crossing_geometry(layout)
    legal_histories = []
    for first, second, third in permutations(obstruction):
        history = prefix + [first, "d5", second, "d4", third]
        try:
            state = REPLAY(history)
        except KeyError:
            continue
        assert state == REPLAY(audit["exact_counterline"])
        assert PAWNS(state) == {CELL("e4")}
        legal_histories.append(history)
    assert len(legal_histories) == 2

    assert cutters(layout, "d3", "c3") == ["Vc2", "Vc3"]
    assert cutters(layout, "c3", "b3") == ["Vb3"]
    assert cutters(layout, "c3", "c4") == ["Hb3", "Hc3"]
    assert not RULES["compatible"](GRAPH["WALL"]("Hb3"), (GRAPH["WALL"]("Vb3"),))
    assert GRAPH["EDGE"](CELL("d3"), CELL("d4")) in WALL_EDGES[GRAPH["WALL"]("Hc3")]
    assert CELL("c2") not in GRAPH["neighbors"](CELL("c3"), RULES["closed"](layout))
    witness = prefix + ["Vc2", "d5", "d4", "d3", "Vh6"]
    state = REPLAY(witness)
    assert state[:4] == (CELL("d3"), CELL("d4"), 0, (3, 2))
    assert all(q[0] >= 4 for q in PAWNS(state))

    result = {"prefix_through_Vd5": prefix, "compatible_triple_tests": table,
              "all_d4_blocking_histories": legal_histories, "d3_blocking_example": witness,
              "d3_A_pawn_moves": sorted(map(NAME, PAWNS(state)))}
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print("One legal d4 obstruction with two histories. Any d3 obstruction requires V(c,2).")


if __name__ == "__main__":
    main()

