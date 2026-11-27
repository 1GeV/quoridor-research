"""Reduce exact one-spend b5 arrivals after the four initial pawn replies."""
from itertools import pairwise
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
MODEL = run_path(str(HERE / "103-verify-seam-guarded-continuation.py"))
REF = run_path(str(HERE / "86-verify-b7-policy.py"))
ACTIONS, REPLAY = REF["actions"], REF["replay"]
RULES, CELL, NAME = (MODEL[key] for key in ("RULES", "CELL", "NAME"))
OUT = HERE / "200-ve3-pawn-first-one-spend-check.json"
BASELINE_WALL_CASES = (
    "Ha1 Ha7 Ha8 Hb1 Hb7 Hb8 Hc1 Hc7 Hd1 He1 Hf1 Hg1 Hh1 "
    "Va1 Va7 Vb1 Vb4 Vb5 Vb6 Vb7 Vb8 Vc1 Vd1 Ve1 Vf1 Vg1 Vh1"
).split()


def load(name):
    return json.loads((HERE / name).read_text(encoding="utf-8-sig"))


def endpoints(path, b, initial, wall=None, added=None):
    """Permit one exact placement on the normal route or only pawn replies."""
    grids = [RULES["closed"](initial)]
    layers = {0: {b}}
    if added is not None:
        grids.append(RULES["closed"](added))
        a_goals = RULES["goal_component"](added, 9)
        b_goals = RULES["goal_component"](added, 1)
        layers[1] = set()
    for i, (origin, target) in enumerate(pairwise(path)):
        after = {key: set() for key in layers}
        for spent, squares in layers.items():
            if not squares:
                continue
            assert MODEL["EDGE"](origin, target) not in grids[spent]
            assert squares.isdisjoint({origin, target})
            for b in squares:
                moves = tuple(RULES["movable"](b, target, grids[spent]))
                assert moves
                assert all(q[1] != 1 for q in moves)
                after[spent].update(moves)
                if added is not None and spent == 0 and (i or wall != "He4"):
                    if target in a_goals and b in b_goals:
                        after[1].add(b)
        layers = after
    return layers


def compose():
    entrance = load("197-ve3-he4-switch-check.json")
    history = entrance["history"]
    predecessor = REPLAY(history)
    assert len(history) == 43 and predecessor[:4] == (CELL("d5"), CELL("g4"), 1, (3, 3))
    reference = predecessor[4]
    start_menu = ACTIONS(predecessor)
    known = {}
    earlier = load("196-ve3-other-entrance-continuations-check.json")
    earlier["Hf4"] = load("195-ve3-hf4-continuation-check.json")
    for wall, policy in earlier.items():
        assert policy["history"] == history + [wall]
        known[wall] = policy["absolute_deadlines"]
    sample = load("198-ve3-two-entrance-finishes-check.json")
    for wall in BASELINE_WALL_CASES:
        policy = sample[wall]
        assert wall in start_menu and start_menu[wall][3] == (3, 2)
        known[wall] = policy["normal"]["live"]["absolute_deadlines"]
    normal = MODEL["path_cells"](entrance["normal_route"])
    detour = MODEL["path_cells"](entrance["detour_route"])
    assert normal[-1] == detour[-1] == CELL("b5")
    result, direct_labels = {}, set()
    for pawn, start in sorted(start_menu.items()):
        if pawn[0] in "HV":
            continue
        assert start[:4] == (CELL("d5"), CELL(pawn), 0, (3, 3))
        assert entrance["tested"][pawn]["normal"]["half_turn"] == 59
        assert entrance["tested"][pawn]["detour"]["half_turn"] == 63
        zero = endpoints(normal, start[1], start[4])[0]
        assert zero
        direct = {}
        for (orientation, x, y), board in RULES["wall_layouts"](reference):
            wall = orientation + NAME((x, y))
            layers = endpoints(normal, start[1], reference, wall, board)
            assert layers[0] == zero
            if not layers[1]:
                continue
            if wall in known:
                assert start_menu[wall][4] == board
            direct_labels.add(wall)
            dest = set(map(NAME, layers[1]))
            deadlines = {q: t for q, t in known.get(wall, {}).items() if q in dest}
            direct[wall] = {"arrivals": sorted(dest), "covered": deadlines,
                            "open": sorted(dest - deadlines.keys())}
        cut = ACTIONS(ACTIONS(start)["e5"])["He4"]
        assert cut[3] == (3, 2) and cut[4] == start_menu["He4"][4]
        detour_dest = set(map(NAME, endpoints(detour, cut[1], cut[4])[0]))
        assert detour_dest
        deadlines = {q: t + 4 for q, t in known["He4"].items() if q in detour_dest}
        result[pawn] = {"direct_zero_spend": sorted(map(NAME, zero)), "direct_one_spend": direct,
                        "detour_only_He4": {"arrivals": sorted(detour_dest), "covered": deadlines,
                                             "open": sorted(detour_dest - deadlines.keys())}}
    assert set(result) == {"f4", "g3", "g5", "h4"}
    return {"history": history, "arrival_data": result, "known_wall_policy_count": len(known),
            "potential_direct_walls": sorted(direct_labels)}


def main():
    assert sys.flags.optimize == 0
    result = compose()
    if sys.argv[1:] == ["--record"]:
        OUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert not sys.argv[1:] and load(OUT.name) == result
    for pawn, case in result["arrival_data"].items():
        direct = case["direct_one_spend"]
        detour = case["detour_only_He4"]
        print(pawn, "normal exact one-spend", sum(len(v["covered"]) for v in direct.values()),
              "of", sum(len(v["arrivals"]) for v in direct.values()),
              "detour", len(detour["covered"]), "/", len(detour["arrivals"]))


if __name__ == "__main__":
    main()
