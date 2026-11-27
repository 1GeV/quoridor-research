"""Finish the residual three-spend families using a shared last-wall proof."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
FAR = run_path(str(HERE / "216-verify-d5-c5-i8-one-spend.py"))
ENGINE, REPLAY, CELL, NAME, RULES, load = (
    FAR[key] for key in ("ENGINE", "REPLAY", "CELL", "NAME", "RULES", "load")
)
SPENT = run_path(str(HERE / "151-verify-seam-last-wall-transfer.py"))
GRAPH = ENGINE["GRAPH"]
OUT = HERE / "232-d5-far-three-spend-residual-check.json"


def start_actions(state, wins):
    a, b, _, stocks, board = state
    closed = RULES["closed"](board)
    for action in wins:
        if not wins[action]:
            continue
        if action[0] in "HV":
            if not RULES["compatible"](GRAPH["WALL"](action), board):
                continue
            child = GRAPH["add_wall"](board, action)
            if a not in RULES["goal_component"](child, 9) or b not in RULES["goal_component"](child, 1):
                continue
            yield action, (a, b, 1, (stocks[0] - 1, stocks[1]), child)
        else:
            pivot = CELL(action)
            if pivot in RULES["movable"](a, b, closed):
                yield action, (pivot, b, 1, stocks, board)


def pawns(after):
    a, b, side, stocks, board = after
    assert side == 1
    for q in set(RULES["movable"](b, a, RULES["closed"](board))):
        assert q[1] > 1
        yield NAME(q), (a, q, 0, stocks, board)


def verify(saved=None, previous=None, earlier=None, before=None):
    if previous is None:
        previous = load("230-d5-far-three-spend-exact-check.json")
    if earlier is None:
        earlier = load("222-d5-far-two-guard-completion-check.json")
    if before is None:
        before = load("231-d5-far-three-spend-last-wall-check.json")
    history = previous["history"]
    assert history == earlier["history"] == before["history"]
    reference = REPLAY(history + ["g5", "Vd3"])[4]
    far = set(map(CELL, earlier["defender_layers"][0]))
    c6_tree = {} if saved is None else saved["c6_last_wall"]["tree"]
    c6_deadline = None
    if saved is None or c6_tree:
        try:
            c6_deadline = SPENT["verify"](CELL("c6"), reference, far, c6_tree, saved is None)["deadline"]
        except (RuntimeError, AssertionError) as error:
            assert saved is None
            print("c6 completion tree gap", error, flush=True)
            c6_tree = {}
    wins = {"b5": before["pivots"]["b5"]["deadline"],
            "c4": before["pivots"]["c4"]["deadline"], "c6": c6_deadline,
            **{g: t["deadline"] for g, t in earlier["last_wall"].items()}}
    tasks = {}
    for key in previous["open"]:
        *walls, square = key.split("/")
        board = reference
        for wall in walls:
            board = GRAPH["add_wall"](board, wall)
        tasks[key] = (CELL("c5"), CELL(square), 0, (3, 1), board)

    plans = {} if saved is None else saved["policies"]
    if saved is None:
        engine = ENGINE["Adaptive"](33, 590000, 34000)
        try:
            for key, state in sorted(tasks.items()):
                for action, pos in start_actions(state, wins):
                    cases = {}
                    for pawn, child in sorted(pawns(pos)):
                        policy = engine.leaf(child)
                        if policy is None:
                            break
                        cases[pawn] = policy
                    else:
                        assert cases
                        plans[key] = {"first_action": action, "pawn_replies": cases}
                        break
        except ENGINE["BudgetReached"]:
            pass
    counts = Counter()
    bounds = {}
    for key, plan in sorted(plans.items()):
        selected = dict(start_actions(tasks[key], wins))[plan["first_action"]]
        replies = dict(pawns(selected))
        assert replies.keys() == plan["pawn_replies"].keys() and replies
        rank = max(ENGINE["PREVIOUS"]["check"](child, plan["pawn_replies"][pawn], counts)
                   for pawn, child in replies.items())
        bounds[key] = max(56 + rank, wins[plan["first_action"]])
    return {"history": history, "c6_last_wall": {"tree": c6_tree, "deadline": c6_deadline},
            "policies": plans, "bounds": bounds, "open": sorted(tasks.keys() - plans.keys()),
            "counts": dict(counts)}


def main():
    assert sys.flags.optimize == 0
    record = sys.argv[1:] == ["--record"]
    assert record or not sys.argv[1:]
    saved = None if record else load(OUT.name)
    result = verify(saved)
    if record:
        OUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert result == saved
    print("c6 last wall deadline", result["c6_last_wall"]["deadline"])
    print("Resolved", len(result["policies"]), "latest", max(result["bounds"].values(), default=None),
          "open", len(result["open"]), result["open"][:9])


if __name__ == "__main__":
    main()
