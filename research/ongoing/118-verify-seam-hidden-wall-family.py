"""Certify all immediate third walls for a common family of two early walls."""
from collections import deque
from itertools import combinations
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
PROBE = run_path(str(HERE / "111-probe-seam-vb4.py"))
TRANSFER, GRAPH, RULES = (PROBE[key] for key in ("Q", "G", "F"))
CELL, NAME, PREFIX = (PROBE[key] for key in ("CELL", "NAME", "PREFIX"))
BASE = PROBE["R"]["BASE"]
B5, C5 = map(CELL, ("b5", "c5"))
WALL_EDGES = RULES["rules"]["EDGES"]


def find_path(layout, start, target):
    closed = RULES["closed"](layout)
    parents = {start: None}
    pending = deque([start])
    while pending:
        current = pending.popleft()
        if target(current):
            path = [current]
            while parents[path[-1]] is not None:
                path.append(parents[path[-1]])
            return tuple(reversed(path))
        for other in sorted(GRAPH["neighbors"](current, closed)):
            if other not in parents:
                parents[other] = current
                pending.append(other)
    return None


class ProtectedPolicy:
    def __init__(self):
        self.edges = set(GRAPH["path_edges"]((C5, B5)))
        self.placements = set()

    def witness(self, route):
        self.edges.update(GRAPH["path_edges"](route))
        return list(map(NAME, route))

    def place(self, layout, defenders, wall, use_goal_paths=False):
        repaired = PROBE["wall"](B5, layout, defenders, wall)
        assert repaired is not None
        slot = GRAPH["WALL"](wall)
        self.placements.add(slot)
        if use_goal_paths:
            starts = [(B5, 9), *((square, 1) for square in sorted(defenders))]
            records = []
            for start, goal in starts:
                route = find_path(repaired, start, lambda point: point[1] == goal)
                assert route is not None, (start, goal, wall)
                records.append(self.witness(route))
            return repaired, {"goal_paths": records}
        detours = []
        for p, q in sorted(WALL_EDGES[slot]):
            route = find_path(repaired, p, lambda point: point == q)
            assert route is not None, (p, q, wall)
            detours.append(self.witness(route))
        return repaired, {"detours": detours}

    def route(self, layout, defenders, plan):
        wall, route = plan
        path = GRAPH["path_cells"](route)
        assert path[0] == B5 and path[-1][1] == 9
        self.witness(path)
        protection = None
        if wall is not None:
            layout, protection = self.place(layout, defenders, wall)
            GRAPH["check_cuts"](layout, GRAPH["path_edges"](path), B5, defenders)
            defenders = GRAPH["project"](defenders, B5, RULES["closed"](layout))
        GRAPH["verify_finish"](layout, path, defenders, b_has_walls=True)
        return {"A_wall": wall, "route": route, "wall_witness": protection,
                "bound": 2 * len(path) - 3 + 2 * bool(wall)}


def main():
    assert not sys.flags.optimize
    reference = BASE["REPLAY"](PREFIX)
    initial = reference[4]
    closed = RULES["closed"](initial)
    defenders = {reference[1]}
    for _ in range(4):
        defenders = {q for b in defenders for q in GRAPH["neighbors"](b, closed)}
    assert len(defenders) == 15 and not defenders & {B5, C5}
    protected = ProtectedPolicy()
    wall_menu = {}
    for reply, layout, possible in PROBE["replies"](B5, initial, defenders):
        if reply == "pawn":
            continue
        if reply != "Ha7":
            plan = (("Hc7", "b5 b6 b7 a7 a8 a9") if reply == "Va8"
                    else PROBE["finish"](B5, layout, frozenset(possible), 8))
            assert plan is not None, reply
            wall_menu[reply] = protected.route(layout, possible, plan)
            continue
        guarded, witness = protected.place(layout, possible, "Vb8", use_goal_paths=True)
        responses = {}
        for next_reply, trial, projected in PROBE["replies"](B5, guarded, possible):
            plan = PROBE["finish"](B5, trial, frozenset(projected), 8)
            assert plan is not None, next_reply
            responses[next_reply] = protected.route(trial, projected, plan)
        wall_menu[reply] = {"A_wall": "Vb8", "wall_witness": witness, "responses": responses,
                            "bound": 2 + max(row["bound"] for row in responses.values())}

    stage113 = json.loads((HERE / "113-seam-two-wall-pawn-transfer-check.json").read_text(encoding="utf-8"))
    pawn_transfer = {tuple(entry["walls"]): entry["first_A_start"] for entry in stage113["layout_audit"]}
    allowed = {}
    for slot, layout in RULES["wall_layouts"](initial):
        if WALL_EDGES[slot] & protected.edges:
            continue
        if any(not RULES["compatible"](placement, layout) for placement in protected.placements):
            continue
        allowed[slot[0] + NAME(slot[1:])] = layout
    pairs = []
    for first, second in combinations(allowed, 2):
        if not RULES["compatible"](GRAPH["WALL"](second), allowed[first]):
            continue
        layout = GRAPH["add_wall"](allowed[first], second)
        if C5 not in RULES["goal_component"](layout, 9) or not defenders & RULES["goal_component"](layout, 1):
            continue
        pair = tuple(sorted((first, second)))
        assert pawn_transfer[pair] == "b5"
        pairs.append(pair)

    example = next((pair for pair in pairs if pair == ("Hf4", "Hh4")), pairs[0])
    history = PREFIX + [example[0], "d4", "e4", "d3", "f4", "c3", "e4", "c4", "f4", "c5", example[1]]
    start = BASE["REPLAY"](history)
    assert start[:4] == (C5, CELL("f4"), 0, (3, 2))
    count = {
        "wall_replies": len(wall_menu),
        "wall_or_pawn_replies_after_Vb8": len(wall_menu["Ha7"]["responses"]),
        "allowed_early_slots": len(allowed),
        "certified_two_wall_layouts": len(pairs),
        "protected_edges": len(protected.edges),
        "wall_branch_bound_from_turn_54": 2 + max(row["bound"] for row in wall_menu.values()),
    }
    assert 0 < count["certified_two_wall_layouts"]
    report = {"prefix": PREFIX, "counts": count, "allowed_early_walls": sorted(allowed),
              "early_pairs": sorted(pairs), "example_history": history, "B_wall_policy": wall_menu,
              "protected_edges": sorted(tuple(map(NAME, edge)) for edge in protected.edges),
              "A_wall_labels": sorted(slot[0] + NAME(slot[1:]) for slot in protected.placements)}
    (HERE / "118-seam-hidden-wall-family-check.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(count, indent=2))
    print("Example early pair", example)


if __name__ == "__main__":
    main()

