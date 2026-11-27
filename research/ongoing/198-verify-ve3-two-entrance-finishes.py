"""Replay both b5 exits for selected wall-first replies to Ve3."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
FINISH = run_path(str(HERE / "195-verify-ve3-hf4-continuation.py"))
EXIT = run_path(str(HERE / "194-verify-ve3-b5-exit.py"))
ENTRY = EXIT["FRONTIER"]
ACTIONS, REPLAY, GRAPH, CELL, NAME, load = (
    FINISH[key] for key in ("ACTIONS", "REPLAY", "GRAPH", "CELL", "NAME", "load")
)
LEAVES, ZERO = FINISH["LEAVES"], FINISH["ZERO"]
OUT = HERE / "198-ve3-two-entrance-finishes-check.json"
DEFAULT_REPLIES = ("Ha7", "Ha8", "Va7", "Ha1")


def one_wall_finish(reference, layers, at_b5, saved):
    projected = {NAME(b): (CELL("b5"), b, 0, (3, 1), reference) for b in layers[0]}
    proofs = {} if saved is None else saved["policies"]
    if saved is None:
        discovery = LEAVES["Adaptive"](12, 160000, 8000)
        try:
            for name, state in sorted(projected.items()):
                try:
                    plan = ZERO["generate_policy"](state, discovery)
                except (AssertionError, KeyError):
                    plan = discovery.cover(state, 2, 8)
                if plan is not None:
                    proofs[name] = plan
        except LEAVES["BudgetReached"]:
            pass
    assert proofs.keys() <= projected.keys()
    counts = Counter()
    deadlines = {name: at_b5 + LEAVES["PREVIOUS"]["check"](projected[name], plan, counts)
                 for name, plan in sorted(proofs.items())}
    return {"policies": proofs, "deadlines": deadlines,
            "open": sorted(projected.keys() - proofs.keys()), "counts": dict(counts)}


def finish(state, path, arrival, saved, generate_policy=None):
    _, b, turn, stocks, reference = state
    assert turn == 0 and stocks[0] == 3 and stocks[1] in (1, 2)
    budget = stocks[1]
    at_b5 = arrival + 1
    layers = EXIT["envelopes"](reference, path, b, budget)
    assert set(layers) == set(range(budget + 1))
    rows = {str(walls): sorted(map(NAME, squares)) for walls, squares in layers.items()}
    if budget == 1:
        live = one_wall_finish(reference, layers, at_b5, None if saved is None else saved["live"])
        complete = not live["open"]
        bounds = list(live["deadlines"].values())
    else:
        live = FINISH["two_wall_finish"](reference, rows, at_b5,
                                        None if saved is None else saved["live"], 12, generate_policy)
        complete = not live["zero_spent_open"] and not live["one_spent_pawn_targets_open"]
        complete &= "last_wall_finish_by" in live
        bounds = list(live["absolute_deadlines"].values())
        if "last_wall_finish_by" in live:
            bounds.append(live["last_wall_finish_by"])

    spent = {}
    if saved is None or saved["spent"]:
        sprint = {} if saved is None else saved["spent"]["tree"]
        try:
            len_to_win = EXIT["CORRIDOR"]["route_tree"](
                reference, layers[budget], budget, sprint, saved is None, budget)
        except RuntimeError:
            assert saved is None
        else:
            spent = {"tree": sprint, "deadline": at_b5 + len_to_win}
            bounds.append(spent["deadline"])
    return {"b5_after": at_b5, "projection": rows, "live": live, "spent": spent,
            "complete": bool(complete and spent), "deadline": max(bounds, default=None)}


def verify(reply, source, initial, saved=None):
    start = ACTIONS(initial)[reply]
    detour = ACTIONS(ACTIONS(start)["e5"])["He4"]
    assert start[3] == (3, 2) and detour[3] == (3, 1)
    normal_path = GRAPH["path_cells"](source["normal_route"])
    detour_path = GRAPH["path_cells"](source["detour_route"])
    assert ENTRY["inspect"](start, normal_path, first_reply_excluded=("He4",)) == (
        source["tested"][reply]["normal"])
    assert ENTRY["inspect"](detour, detour_path, start_half_turn=46) == (
        source["tested"][reply]["detour"])
    result = {}
    for tag, state, path in (("normal", start, normal_path), ("detour", detour, detour_path)):
        result[tag] = finish(state, path, source["tested"][reply][tag]["half_turn"],
                             None if saved is None else saved[tag])
        case = result[tag]
        print(reply, tag, "complete", case["complete"], "deadline", case["deadline"],
              "open", {k: v for k, v in case["live"].items() if "open" in k}, flush=True)
    return result


def main():
    assert sys.flags.optimize == 0
    record = sys.argv[1:2] == ["--record"]
    assert record or not sys.argv[1:]
    frontier = load("197-ve3-he4-switch-check.json")
    initial = REPLAY(frontier["history"])
    old = load(OUT.name) if OUT.exists() else {}
    targets = sys.argv[2:] or (DEFAULT_REPLIES if record else sorted(old))
    assert targets and all(reply[0] in "HV" and reply in frontier["covered"] for reply in targets)
    for reply in targets:
        print("Checking", reply, flush=True)
        result = verify(reply, frontier, initial, None if record else old[reply])
        if record:
            old[reply] = result
            OUT.write_text(json.dumps(old, separators=(",", ":")) + "\n", encoding="utf-8")
        else:
            assert old[reply] == result


if __name__ == "__main__":
    main()
