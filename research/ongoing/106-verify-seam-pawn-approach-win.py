"""Verify a full-rule win after the seam approach with zero B wall turns."""
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
BASE = run_path(str(HERE / "103-verify-seam-guarded-continuation.py"))
RULES, CELL, NAME, REPLAY, WALL, PATH = (BASE[k] for k in
                                         ("RULES", "CELL", "NAME", "REPLAY", "WALL", "path_cells"))
ACTIONS = BASE["SEAM"]["ACTIONS"]
B5 = CELL("b5")
SHAFT = "b5 b6 b7 b8 b9"
WEST = "b5 b6 b7 a7 a8 a9"
CENTER = "b5 b6 b7 c7 c8 c9"
C6 = "b5 b6 c6 c7 c8 c9"
C5 = "b5 c5 c6 c7 c8 c9"

FIRST = {
    "Ha8": ("Hb7", "b5 b6 b7 a7 a8 b8 c8 c9"),
    "Hb7": ("Vb8", WEST),
    "Hb8": ("Hb7", WEST),
    "Va7": (None, SHAFT),
    "Va8": ("Hb8", WEST),
}
FIRST_DEFAULT = ("Va7", SHAFT)

SECOND = {
    "Hc3": ("Vb4", C6),
    "Hc5": (None, CENTER),
    "Vb5": (None, CENTER),
    "Hd5": (None, C5),
    "Vb6": (None, C5),
    "Vb3": ("Hc5", C6),
    "Vb4": ("Hc5", C6),
}
SECOND_DEFAULT = ("Hc5", CENTER)


def legal_wall(layout, defenders, name):
    trial = BASE["add_wall"](layout, name)
    assert B5 in RULES["goal_component"](trial, 9)
    assert defenders <= RULES["goal_component"](trial, 1)
    return trial


def defender_observations(layout, defenders):
    assert B5 not in defenders
    for slot, trial in RULES["wall_layouts"](layout):
        if B5 in RULES["goal_component"](trial, 9):
            allowed = defenders & RULES["goal_component"](trial, 1)
            if allowed:
                yield slot[0] + NAME(slot[1:]), trial, allowed
    # One policy handles all pawn replies. The stay and unrestricted
    # two-edge jump paths in the projection are extra possibilities.
    yield "pawn", layout, BASE["project"](defenders, B5, RULES["closed"](layout))


def verify_plan(layout, defenders, plan):
    wall, route = plan
    cells = PATH(route)
    assert cells[0] == B5
    edges = BASE["path_edges"](cells)
    if wall:
        layout = legal_wall(layout, defenders, wall)
        BASE["check_cuts"](layout, edges, B5, defenders)
        defenders = BASE["project"](defenders, B5, RULES["closed"](layout))
    layers = BASE["verify_finish"](layout, cells, defenders, b_has_walls=True)
    bound = 2 * len(cells) - 3 + 2 * bool(wall)
    return {"A_wall": wall, "route": route, "bound": bound, "layers": layers}


def after_ha7(layout, defenders):
    repaired = legal_wall(layout, defenders, "Vb8")
    plans = {}
    for reply, child, projected in defender_observations(repaired, defenders):
        if reply == "Vd5":
            near = projected & {CELL("c3"), CELL("d4")}
            far = projected - near
            assert len(near) == 2 and len(far) == 17
            close_policy = verify_plan(child, near, ("Hc5", CENTER))
            far_policy = verify_plan(child, far, (None, C5))
            plans[reply] = {"B_near": sorted(map(NAME, near)), "near_policy": close_policy,
                            "B_far": sorted(map(NAME, far)), "far_policy": far_policy,
                            "bound": max(close_policy["bound"], far_policy["bound"])}
        else:
            plans[reply] = verify_plan(child, projected, SECOND.get(reply, SECOND_DEFAULT))
    assert len(plans) == 77 and SECOND.keys() <= plans.keys()
    return {"A_wall": "Vb8", "B_second_observation": plans,
            "bound": 2 + max(item["bound"] for item in plans.values())}


def main():
    assert not sys.flags.optimize
    checked = json.loads((HERE / "103-seam-guarded-continuation-check.json").read_text(encoding="utf-8"))
    prefix = checked["prefix"]
    repair = REPLAY(prefix)
    layout = repair[4]
    closed = RULES["closed"](layout)
    defenders = {repair[1]}
    for _ in range(6):
        defenders = {q for b in defenders for q in BASE["neighbors"](b, closed)}
    assert len(defenders) == 19
    c5 = CELL("c5")
    assert B5 in BASE["neighbors"](c5, closed)
    assert not defenders & {c5, B5} and all(b[1] > 1 for b in defenders)

    first_plans = {}
    for reply, child, projected in defender_observations(layout, defenders):
        if reply == "Ha7":
            first_plans[reply] = after_ha7(child, projected)
        else:
            first_plans[reply] = verify_plan(child, projected, FIRST.get(reply, FIRST_DEFAULT))
    assert len(first_plans) == 84 and FIRST.keys() <= first_plans.keys()
    bound = 2 + max(item["bound"] for item in first_plans.values())
    assert bound == 17

    branch = ["b5", "Ha7", "Vb8", "Vd5"]
    near_history = prefix + ["f5", "d4", "e5", "d3", "d5", "c3", "d4", "c4", "d3", "c5", "c3"] + branch
    far_history = prefix + ["e4", "d4", "f4", "d3", "e4", "c3", "f4", "c4", "e4", "c5", "f4"] + branch
    near, far = REPLAY(near_history), REPLAY(far_history)
    assert len(near_history) == len(far_history) == 58
    assert near[:4] == (B5, CELL("c3"), 0, (2, 2))
    assert far[:4] == (B5, CELL("f4"), 0, (2, 2))
    assert near[4] == far[4] and "Hc5" in ACTIONS(near)

    result = {"prefix": prefix, "B_squares": sorted(map(NAME, defenders)), "A_first": "b5",
              "B_first_observation": first_plans, "illustrative_histories": [near_history, far_history],
              "bound_after_half_turn_54": bound, "latest_winning_half_turn": 54 + bound}
    (HERE / "106-seam-pawn-approach-win-check.json").write_text(
        json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print("Verified all 19 projected pawn-only approach endpoints against full future play. Deadline: half-turn 71.")


if __name__ == "__main__":
    main()

