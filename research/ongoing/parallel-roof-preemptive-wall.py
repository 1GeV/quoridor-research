"""Verify all immediate replies to V(a,5) instead of the distance-six sprint."""
import argparse
import json
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
REPAIR = run_path(str(HERE / "parallel-roof-sprint-wall-repair.py"))
SOLVER, ROOF, REPLAY = (REPAIR[key] for key in ("SOLVER", "ROOF", "REPLAY"))
SLOTS, EDGES = (SOLVER["RULES"][key] for key in ("SLOTS", "EDGES"))
CERTIFICATE = HERE / "parallel-roof-preemptive-wall-certificate.json"
PREEMPTIVE = ("V", 1, 5)
COMPENSATE = ("V", 2, 6)


def successors():
    prefix = [*ROOF["prefix"], *REPAIR["PREPARATION"]]
    (a, b), layout, stocks = ROOF["move_prefix"](prefix)
    assert stocks == [6, 7]
    assert ROOF["can_place"](PREEMPTIVE, layout, (a, b))
    layout = (*layout, PREEMPTIVE)
    closed = ROOF["deleted"](layout)
    assert ROOF["goal_distance"](b, 1, closed) == 9
    for nxt in sorted(ROOF["movable"](b, a, closed)):
        yield ROOF["describe"](nxt), a, nxt, layout, 7, (), 6, 1

    unchanged_strip = 0
    for w in SLOTS:
        if not ROOF["can_place"](w, layout, (a, b)):
            continue
        if all(min(p[1], q[1]) < 7 for p, q in EDGES[w]):
            unchanged_strip += 1
            continue
        name = f"{w[0]}({chr(96 + w[1])},{w[2]})"
        if w == ("H", 1, 8):
            floor, extra_walls, limit = 7, (COMPENSATE,), 7
        elif w == ("H", 2, 8):
            floor, extra_walls, limit = 7, (), 8
        elif w[0] == "V" and w[2] == 7 and 3 <= w[1] <= 6:
            floor, extra_walls, limit = 6, (), 8
        else:
            floor, extra_walls, limit = 7, (), 6
        yield name, a, b, (*layout, w), floor, extra_walls, limit, 1
    assert unchanged_strip
    yield "strip-preserving wall", a, b, layout, 7, (), 6, unchanged_strip


def generate():
    def bounded_plan(model, a, b):
        for turns in range(max(1, model.optimistic_a.get(a, 82)), 9):
            if model.rank(a, b, turns) is not None:
                return turns
        return None

    SOLVER["Sprint"].plan = bounded_plan
    strategies = {}
    for name, a, b, layout, floor, walls, limit, _ in successors():
        plan = SOLVER["solve"](a, b, layout, floor, walls)
        assert plan is not None, name
        assert plan["max_total_A_turns"] <= limit, name
        strategies[name] = plan
    CERTIFICATE.write_text(json.dumps(strategies, indent=2) + "\n", encoding="utf-8")


def replay():
    proofs = json.loads(CERTIFICATE.read_text(encoding="utf-8"))
    counts = {"B_pawn_replies": 0, "B_walls_preserving_rows_7_to_9": 0,
              "B_walls_changing_rows_7_to_9": 0, "sprint_nodes": 0}
    deadlines = {}
    for name, a, b, layout, floor, walls, limit, multiplicity in successors():
        proof = proofs.pop(name)
        if walls:
            assert proof["preparation"] == [[0, "c5", list(COMPENSATE)]]
        result = REPLAY["replay_plan"](
            a, b, layout, walls, proof, floor=floor, limit=limit, stock=5
        )
        counts["sprint_nodes"] += result[2]
        if name == "strip-preserving wall":
            counts["B_walls_preserving_rows_7_to_9"] += multiplicity
        elif name[0] in "HV":
            counts["B_walls_changing_rows_7_to_9"] += multiplicity
        else:
            counts["B_pawn_replies"] += multiplicity
        deadlines[name] = 25 + 2 * proof["max_total_A_turns"]
    assert not proofs
    return {**counts, "last_finishing_half_turn": max(deadlines.values()), "deadlines": deadlines}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--generate", action="store_true")
    if parser.parse_args().generate:
        generate()
    print(json.dumps(replay(), indent=2))
