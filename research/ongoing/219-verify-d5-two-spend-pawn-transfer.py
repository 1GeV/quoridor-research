"""Audit the pawn alternative with two early walls and B at h8 or i7."""
from collections import Counter
from functools import lru_cache
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
MODEL = run_path(str(HERE / "200-verify-ve3-pawn-first-one-spend.py"))
GRAPH = MODEL["MODEL"]
RULES, CELL, NAME, REPLAY, load = (
    MODEL[key] for key in ("RULES", "CELL", "NAME", "REPLAY", "load")
)
OUT = HERE / "219-d5-two-spend-pawn-transfer-check.json"
C5 = CELL("c5")
ACTION_MENU = ("b5", "c6", "Ha8", "Ha7", "Hb8", "c4")


def first_action(policy):
    if "action" in policy:
        return policy["action"]
    wall, path = policy["finish"]
    return wall or path.split()[1]


def baseline_action(wall):
    return {"Ha7": "Hb8", "Hb8": "Ha7", "Vb4": "c6", "Vb5": "Ha8"}.get(wall, "b5")


@lru_cache(maxsize=25000)
def apply_wall(board, label):
    slot = GRAPH["WALL"](label)
    if RULES["compatible"](slot, board):
        return GRAPH["add_wall"](board, label)
    return None


def can_stand(a, b, board):
    return a in RULES["goal_component"](board, 9) and b in RULES["goal_component"](board, 1)


def a_move(b, board, label, reserve):
    if not can_stand(C5, b, board):
        return None
    if label[0] in "HV":
        changed = apply_wall(board, label)
        if changed is not None and can_stand(C5, b, changed):
            return C5, (2, reserve), changed
    else:
        q = CELL(label)
        if q in RULES["movable"](C5, b, RULES["closed"](board)):
            return q, (3, reserve), board
    return None


def compose():
    projection = load("215-d5-c5-pawn-approach-check.json")
    history = projection["history"]
    base = REPLAY(history + ["g5", "Vd3"])[4]
    extra = projection["outside_f4_envelope"]["2"]
    assert extra == ["h8", "i7"]
    pool = set(projection["defender_layers"]["f4"]["1"])
    patterns = load("217-d5-i8-policy-transfer-check.json")["policies"]
    patterns.update(load("218-d5-i8-vertical-repairs-check.json")["policies"])
    assert len(patterns) == 80
    layouts = {o + NAME((x, y)): trial for (o, x, y), trial in RULES["wall_layouts"](base)}
    result, uncovered, counts = {}, {}, Counter()
    for first, first_layout in sorted(layouts.items()):
        for (o, x, y), pair in RULES["wall_layouts"](first_layout):
            second = o + NAME((x, y))
            if second <= first:
                continue
            assert second in layouts
            for label in extra:
                b = CELL(label)
                if not can_stand(C5, b, pair):
                    continue
                key = first + "/" + second + "/" + label
                counts["legal_states"] += 1
                missed = {}
                for action in ACTION_MENU:
                    branch = a_move(b, pair, action, 2)
                    if branch is None:
                        continue
                    a, stocks, board = branch
                    matching = {}
                    missing = []
                    for q in sorted(set(RULES["movable"](b, a, RULES["closed"](board)))):
                        target = NAME(q)
                        if q[1] == 1:
                            missing.append(target)
                            continue
                        assert can_stand(a, q, board)
                        for old, later in ((first, second), (second, first)):
                            if target == "i8":
                                if old not in patterns or first_action(patterns[old]) != action:
                                    continue
                            elif target not in pool or baseline_action(old) != action:
                                continue
                            model = a_move(q, layouts[old], action, 3)
                            if model is None:
                                continue
                            a0, reserve, tmp = model
                            new_layout = apply_wall(tmp, later)
                            assert (a0, q, 0, (reserve[0], reserve[1] - 1), new_layout) == (
                                a, q, 0, stocks, board)
                            matching[target] = old
                            break
                        else:
                            missing.append(target)
                    assert matching or missing
                    if not missing:
                        result[key] = {"action": action, "matches": matching}
                        counts["A_" + action] += 1
                        break
                    missed[action] = missing
                else:
                    uncovered[key] = missed
    counts["unmatched_states"] = len(uncovered)
    return {"history": history, "counts": dict(counts), "pawn_reply_covers": result,
            "open_pawn_starts": uncovered}


def main():
    assert sys.flags.optimize == 0
    result = compose()
    if sys.argv[1:] == ["--record"]:
        OUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert not sys.argv[1:] and load(OUT.name) == result
    print(result["counts"])
    print("First pawn gaps", list(result["open_pawn_starts"].items())[:8])


if __name__ == "__main__":
    main()
