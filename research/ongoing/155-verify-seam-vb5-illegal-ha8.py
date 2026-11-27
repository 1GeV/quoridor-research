"""Complete the projected V(b,5) frontier when H(a,8) is illegal."""
from collections import Counter
from itertools import combinations
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
PRIOR = run_path(str(HERE / "154-verify-seam-joint-cut-transfer.py"))
TRANSFER = PRIOR["PRIOR"]
CORE = PRIOR["CORE"]
GRAPH, RULES, CELL, NAME, REPLAY, load = (
    PRIOR[key] for key in ("GRAPH", "RULES", "CELL", "NAME", "REPLAY", "load")
)
PROBE = CORE["PROBE"]
START = CELL("c5")
OUTPUT = HERE / "155-seam-vb5-illegal-ha8-check.json"
WEST = "c5 c4 b4 b5 b6 b7 a7 a8 a9"
SHAFT = "c5 c4 b4 b5 b6 b7 b8 b9"
CENTER = "c5 c6 c7 c8 c9"
DIRECT = {
    ("Ha7", "Va8"): (None, CENTER),
    ("Ha8", "Hb7"): (None, "c5 c6 c7 b7 a7 a8 b8 c8 c9"),
    ("Ha8", "Hc5"): ("Vb8", "c5 c4 b4 b5 b6 b7 c7 c8 c9"),
    ("Ha8", "Vb3"): ("Vb8", CENTER),
    ("Hb7", "Hb8"): (None, "c5 c6 c7 b7 a7 a8 a9"),
    ("Hb8", "Hc7"): ("Hc5", WEST),
    ("Hb8", "Va8"): ("Hc5", WEST),
    ("Hb8", "Vb7"): (None, WEST),
    ("Hc5", "Vb7"): ("Va7", SHAFT),
    ("Hc7", "Va8"): ("Hc5", WEST),
    ("Hc7", "Vb7"): ("Va7", SHAFT),
    ("Hc7", "Vb8"): (None, "c5 c6 c7 b7 b8 b9"),
    ("Vb3", "Vb7"): (None, CENTER),
}


def fixed_finish(board, defenders, wall, route):
    path = GRAPH["path_cells"](route)
    assert path[0] == START
    if wall:
        board = PROBE["wall"](START, board, defenders, wall)
        assert board is not None
        GRAPH["check_cuts"](board, GRAPH["path_edges"](path), START, defenders)
        defenders = GRAPH["project"](defenders, START, RULES["closed"](board))
    GRAPH["verify_finish"](board, path, defenders, b_has_walls=True)
    return 54 + 2 * len(path) - 3 + 2 * bool(wall)


def partition(reference, layer, prefix):
    fixed = GRAPH["add_wall"](reference, "Vb5")
    slots = tuple(slot for slot, _ in RULES["wall_layouts"](fixed))
    observations = Counter()
    direct = {}
    layout_count = 0
    for first, second in combinations(slots, 2):
        if not RULES["compatible"](second, (*fixed, first)):
            continue
        extra = tuple(sorted(slot[0] + NAME(slot[1:]) for slot in (first, second)))
        board = CORE["board_with"](fixed, extra)
        possible = CORE["projected_defenders"](board, layer)
        if not possible or START not in RULES["goal_component"](board, 9):
            continue
        layout_count += 1
        illegal_ha8 = {b for b in possible if PROBE["wall"](START, board, {b}, "Ha8") is None}
        observations["Stage 153"] += len(possible) - len(illegal_ha8)
        defenders = illegal_ha8
        if not defenders:
            continue
        goals = {"Ha7", "Hb8"}
        present = set(extra)
        if goals <= present:
            observations["Stage 103"] += len(defenders)
            continue
        if present & goals:
            missing = next(iter(goals - present))
            eligible = {b for b in defenders if PROBE["wall"](START, board, {b}, missing) is not None}
            observations["Stage 104"] += len(eligible)
            defenders -= eligible
        if not defenders:
            continue
        if any(set(core) <= present for core in CORE["CORES"]):
            observations["Stage 149"] += len(defenders)
            continue
        if "Ha8" in present and PROBE["wall"](START, board, defenders, "Vb7") is not None:
            observations["Stage 117 H(a,8)"] += len(defenders)
            continue
        if "Va8" in present and PROBE["wall"](START, board, defenders, "Ha7") is not None:
            observations["Stage 117 V(a,8)"] += len(defenders)
            continue
        if "Va7" in present and CELL("c4") in GRAPH["neighbors"](START, RULES["closed"](board)):
            observations["Stage 117 V(a,7)"] += len(defenders)
            continue
        assert extra in DIRECT
        wall, route = DIRECT[extra]
        bound = fixed_finish(board, defenders, wall, route)
        history = prefix + ["e4", "d4", "f4", "d3", "e4", "c3", extra[0], "c4",
                            extra[1], "c5", "Vb5"]
        example = REPLAY(history)
        assert len(history) == 54 and example == (START, CELL("e4"), 0, (3, 1), board)
        assert example[1] in defenders
        direct["/".join(extra)] = {"history": history, "plan": [wall, route], "deadline": bound,
                                  "B_squares": sorted(map(NAME, defenders))}
        observations["Direct routes"] += len(defenders)
    assert len(direct) == len(DIRECT)
    return layout_count, dict(observations), direct


def main():
    assert sys.flags.optimize == 0
    earlier = load(TRANSFER["OUTPUT"].name)
    inherited = load("117-seam-four-two-wall-wins-check.json")
    prefix = earlier["prefix"]
    assert prefix == inherited["prefix"]
    assert inherited["uniform_deadline"] == 87
    assert all(pair in inherited["policies"] for pair in ("Ha8/Vb5", "Va7/Vb5", "Va8/Vb5"))
    state = REPLAY(prefix)
    reference = state[4]
    closed = RULES["closed"](reference)
    layers = [{state[1]}]
    for _ in range(4):
        layers.append({q for b in layers[-1] for q in GRAPH["neighbors"](b, closed)})
    assert len(layers[3]) == 11 and len(layers[4]) == 15
    for pivot in (START, CELL("c4")):
        assert not layers[3] & ({pivot} | GRAPH["neighbors"](pivot, closed))

    generate = sys.argv[1:] == ["--generate"]
    if generate:
        stored = {}
    else:
        assert not sys.argv[1:]
        saved = load(OUTPUT.name)
        stored = saved["last_wall_trees"]
    specs = {"Va7": ("c4", ("Va7", "Vb5"), 4), "Va8": ("c5", ("Ha7", "Va8", "Vb5"), 5)}
    wall_deadlines = {"Ha8": earlier["last_wall_reply_deadline"]}
    for family, (pivot, tracked, count) in specs.items():
        records = stored.setdefault(family, {}) if generate else stored[family]
        wall_deadlines[family] = TRANSFER["final_wall_tree"](
            reference, layers[3], records, generate, CELL(pivot), tracked, count)
    assert wall_deadlines == {"Ha8": 75, "Va7": 67, "Va8": 71}
    layout_count, observations, direct = partition(reference, layers[3], prefix)
    result = {"prefix": prefix, "layout_count": layout_count, "observations": observations,
              "direct_routes": direct, "last_wall_trees": stored,
              "last_wall_reply_deadlines": wall_deadlines,
              "projected_vb5_deadline": max(87, *(case["deadline"] for case in direct.values()))}
    if generate:
        OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    else:
        assert saved == result
    print("All", layout_count, "projected three-wall V(b,5) layouts covered.")
    print("Layout-and-square counts", observations)
    print("Last-wall deadlines", wall_deadlines, "Combined deadline", result["projected_vb5_deadline"])


if __name__ == "__main__":
    main()
