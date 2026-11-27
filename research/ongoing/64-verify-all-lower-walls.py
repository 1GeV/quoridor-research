"""Certify H(a,8) against all subsequent strip-preserving B replies."""
import argparse
from functools import cache
import json
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
CHECK = run_path(str(HERE / "62-replay-occupancy-sprints.py"))
S61, S56, RULES = (CHECK[name] for name in ("S61", "S56", "RULES"))
cell, deleted, movable, open_neighbors = (CHECK[name] for name in
                                          ("cell", "deleted", "movable", "open_neighbors"))
describe, can_place = S56["describe"], S56["can_place"]
upper_reply = ("H", 1, 8)
first_preparation = ("H", 6, 2)
palette = (
    ("H", 8, 2), ("V", 1, 3), ("H", 3, 6), ("H", 3, 5),
    ("H", 8, 1), ("H", 1, 1), ("H", 7, 1), ("H", 6, 1),
    ("H", 2, 5), ("H", 4, 5), ("H", 5, 5), ("V", 1, 2), ("V", 1, 4),
    ("H", 2, 1), ("H", 3, 1), ("H", 4, 1), ("H", 5, 1),
)


def initial_replies():
    a, b, prefix = S61["entry"]()
    assert upper_reply in set(S61["upper_replies"](a, b, prefix))
    layout = (*prefix, upper_reply)
    assert can_place(first_preparation, layout, (a, b))
    layout = (*layout, first_preparation)
    replies = {(describe(q),): (q, layout) for q in movable(b, a, deleted(layout))}
    assert set(replies) == {("c3",), ("d4",), ("e3",)}
    for wall, edges in RULES["EDGES"].items():
        if all(min(p[1], q[1]) < 7 for p, q in edges) and can_place(wall, layout, (a, b)):
            replies[wall] = (b, (*layout, wall))
    assert len(replies) == 81
    return a, replies


def generate(a, replies):
    Sprint = run_path(str(HERE / "62-verify-occupancy-sprints.py"))["Sprint"]

    @cache
    def sprint_model(layout):
        return Sprint(deleted(layout), 7)

    @cache
    def plan(b, layout, budget):
        model = sprint_model(layout)
        steps = model.plan(a, b)
        if steps is not None and steps <= budget:
            return steps
        if a[1] - b[1] < 2 or budget <= 6:
            return None
        for wall in palette:
            if not can_place(wall, layout, (a, b)):
                continue
            after = (*layout, wall)
            model = sprint_model(after)
            steps = model.plan(a, b)
            if steps is not None and steps < budget and all(
                plan(q, after, budget - 1) is not None for q in sorted(model.ordinary[b])
            ):
                return wall
        return None

    def sprint(b, layout, steps):
        model = sprint_model(layout)
        nodes = {}
        pending = [(a, b, steps)]
        while pending:
            key = p, q, n = pending.pop()
            if key in nodes:
                continue
            destination = model.rank(p, q, n)
            assert destination is not None
            nodes[key] = destination
            if destination[1] < 9:
                pending.extend((destination, x, n - 1) for x in model.replies(q, destination))
        return {
            "steps": steps,
            "nodes": [[describe(p), describe(q), n, describe(dest)]
                      for (p, q, n), dest in sorted(nodes.items())],
        }

    def preparation(b, layout, budget):
        choice = plan(b, layout, budget)
        assert choice is not None
        if isinstance(choice, int):
            return {"sprint": sprint(b, layout, choice)}
        after = (*layout, choice)
        model = sprint_model(after)
        steps = model.plan(a, b)
        return {
            "wall": choice,
            "stay": sprint(b, after, steps),
            "pawn": {describe(q): preparation(q, after, budget - 1)
                     for q in sorted(model.ordinary[b])},
        }

    certificate = []
    for reply, (b, layout) in sorted(replies.items()):
        certificate.append({"B_reply": reply, "plan": preparation(b, layout, 9)})
        plan.cache_clear()
        sprint_model.cache_clear()
    return certificate


def replay(a, replies, certificate):
    counts = {
        "first_pawn_replies": 0, "first_lower_wall_replies": 0,
        "further_preparation_decisions": 0, "sprint_nodes": 0,
        "worst_finishing_half_turn": 0, "worst_A_preparation_walls_after_half_turn_20": 0,
    }

    def sprint(b, layout, data, budget, spent):
        steps = data["steps"]
        assert 1 <= steps <= budget
        counts["worst_finishing_half_turn"] = max(
            counts["worst_finishing_half_turn"], 19 + 2 * (spent + steps))
        counts["worst_A_preparation_walls_after_half_turn_20"] = max(
            counts["worst_A_preparation_walls_after_half_turn_20"], spent)
        nodes = {(cell(p), cell(q), n): cell(d) for p, q, n, d in data["nodes"]}
        assert len(nodes) == len(data["nodes"])
        pending = [(a, b, steps)]
        reached = set()
        closed = deleted(layout)
        while pending:
            key = p, q, n = pending.pop()
            if key in reached:
                continue
            assert n >= 1 and 7 <= p[1] < 9 and q[1] > 1 and p != q
            reached.add(key)
            destination = nodes[key]
            assert destination[1] >= 7 and destination in set(movable(p, q, closed))
            if destination[1] == 9:
                continue
            assert n >= 2
            adjacent = open_neighbors(q, closed)
            projected = {q} | (adjacent - {destination})
            if destination in adjacent:
                projected |= open_neighbors(destination, closed) - {q}
            pending.extend((destination, x, n - 1) for x in projected)
        assert reached == nodes.keys()
        counts["sprint_nodes"] += len(reached)

    def preparation(b, layout, node, budget, spent):
        assert b[1] > 1
        if "sprint" in node:
            sprint(b, layout, node["sprint"], budget, spent)
            return
        assert a[1] - b[1] >= 2 and spent < 8 and budget >= 2
        counts["further_preparation_decisions"] += 1
        choice = tuple(node["wall"])
        assert can_place(choice, layout, (a, b))
        after = (*layout, choice)
        sprint(b, after, node["stay"], budget - 1, spent + 1)
        next_pawns = open_neighbors(b, deleted(after))
        assert set(node["pawn"]) == set(map(describe, next_pawns))
        for q in sorted(next_pawns):
            preparation(q, after, node["pawn"][describe(q)], budget - 1, spent + 1)

    covered = set()
    for row in certificate:
        reply = tuple(row["B_reply"])
        assert reply in replies and reply not in covered
        covered.add(reply)
        counts["first_pawn_replies" if len(reply) == 1 else "first_lower_wall_replies"] += 1
        b, layout = replies[reply]
        preparation(b, layout, row["plan"], 9, 1)
    assert covered == replies.keys()
    assert counts["worst_finishing_half_turn"] <= 39
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--generate", action="store_true")
    args = parser.parse_args()
    path = HERE / "64-all-lower-walls-certificate.json"
    a, replies = initial_replies()
    if args.generate:
        path.write_text(json.dumps(generate(a, replies), separators=(",", ":")), encoding="utf-8")
    certificate = json.loads(path.read_text(encoding="utf-8-sig"))
    print(json.dumps(replay(a, replies, certificate), indent=2))
