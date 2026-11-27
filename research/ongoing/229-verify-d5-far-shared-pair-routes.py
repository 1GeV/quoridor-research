"""Use frequently shared early wall pairs to cover the far three-spend remainder."""
from collections import Counter
from itertools import combinations
import json
from pathlib import Path
from runpy import run_path
import sys
from time import perf_counter

HERE = Path(__file__).resolve().parent
BASE = run_path(str(HERE / "224-verify-d5-far-obstruction-routes.py"))
GRAPH, RULES, CELL, NAME, REPLAY, load = (
    BASE[key] for key in ("GRAPH", "RULES", "CELL", "NAME", "REPLAY", "load")
)
OUT = HERE / "229-d5-far-shared-pair-routes-check.json"
START = CELL("c5")
GUARDS = ("Ha7", "Hb8")


def validates(board, incoming, path, prep, split):
    assert path[0] == START
    assert not RULES["closed"](board) & GRAPH["path_edges"](path)
    if split:
        assert prep in GUARDS
        closed = RULES["closed"](board)
        assert not incoming & (GRAPH["neighbors"](START, closed) | {START})
        after = {q for b in incoming for q in GRAPH["neighbors"](b, closed)}
        GRAPH["verify_finish"](board, path, after, b_has_walls=True)
    else:
        BASE["check_route"](board, prep, incoming, path)


def discover(reference, defenders, cores):
    selected = {}
    until = perf_counter() + 26
    for core in cores:
        if perf_counter() >= until:
            break
        plans = []
        for prep in BASE["PREPARATIONS"]:
            board = BASE["reference_layout"](reference, core, prep)
            if board is None or START not in RULES["goal_component"](board, 9):
                continue
            incoming = defenders & RULES["goal_component"](board, 1)
            if not incoming:
                continue
            known = {GRAPH["path_cells"](case[3]) for case in GRAPH["CASES"]}
            candidates = set(BASE["PROBE"]["candidates"](START, board, 11)) | known
            open_plans = 0
            for path in sorted(candidates, key=lambda route: (len(route), route)):
                for split in (False, True) if prep in GUARDS else (False,):
                    try:
                        validates(board, incoming, path, prep, split)
                    except AssertionError:
                        continue
                    plan = {"preparation": prep, "path": " ".join(map(NAME, path)), "split": split}
                    plans.append(plan)
                    open_plans += 1
                    break
                if open_plans >= 4:
                    break
        if plans:
            selected[core] = plans
    return selected


def verify(saved=None, prior=None, guarded=None):
    if prior is None:
        prior = load("228-d5-far-one-guard-coverage-check.json")
    if guarded is None:
        guarded = load("222-d5-far-two-guard-completion-check.json")
    history = prior["history"]
    assert guarded["history"] == history
    reference = REPLAY(history + ["g5", "Vd3"])[4]
    defenders = set(map(CELL, guarded["defender_layers"][0]))
    frequency = Counter()
    for layout, squares in prior["residual_layouts"].items():
        for core in combinations(layout.split("/"), 2):
            frequency["/".join(core)] += len(squares)
    cores = sorted((pair for pair, count in frequency.items() if count >= 15),
                   key=lambda pair: (-frequency[pair], pair))
    plans = discover(reference, defenders, cores) if saved is None else saved["templates"]
    assert plans.keys() <= set(cores)
    catalog = {}
    for core, template in plans.items():
        details = []
        for plan in template:
            prep, path = plan["preparation"], GRAPH["path_cells"](plan["path"])
            board = BASE["reference_layout"](reference, core, prep)
            assert board is not None
            incoming = defenders & RULES["goal_component"](board, 1)
            assert incoming
            validates(board, incoming, path, prep, plan["split"])
            when_present = True
            try:
                GRAPH["verify_finish"](board, path, incoming, b_has_walls=True)
            except AssertionError:
                when_present = False
            rank = 2 * len(path) - 3
            bound = 54 + rank + 2 * bool(prep)
            if plan["split"]:
                bound = max(bound, guarded["last_wall"][prep]["deadline"])
            details.append((prep, GRAPH["path_edges"](path), when_present, bound))
        catalog[core] = details

    counts, open_cases = Counter(), {}
    latest = 0
    for triple, squares in prior["residual_layouts"].items():
        labels = triple.split("/")
        layout = reference
        for wall in labels:
            layout = GRAPH["add_wall"](layout, wall)
        candidates = []
        for pair in combinations(labels, 2):
            core = "/".join(pair)
            for prep, edges, when_present, bound in catalog.get(core, ()):
                board = layout
                if prep in labels:
                    if not when_present:
                        continue
                elif prep is not None:
                    if not RULES["compatible"](GRAPH["WALL"](prep), board):
                        continue
                    board = GRAPH["add_wall"](board, prep)
                if edges & RULES["closed"](board) or START not in RULES["goal_component"](board, 9):
                    continue
                candidates.append((core, bound, RULES["goal_component"](board, 1)))
        for name in squares:
            square = CELL(name)
            choices = [(t, k) for k, t, valid in candidates if square in valid]
            if choices:
                bound, key = min(choices)
                counts[key] += 1
                latest = max(latest, bound)
            else:
                open_cases.setdefault(triple, []).append(name)
    assert sum(counts.values()) + sum(map(len, open_cases.values())) == prior["counts"]["open_positions"]
    return {"history": history, "templates": plans, "covered": dict(sorted(counts.items())),
            "open": open_cases, "deadline": latest}


def main():
    assert sys.flags.optimize == 0
    record = sys.argv[1:] == ["--record"]
    assert record or not sys.argv[1:]
    saved = None if record else load(OUT.name)
    result = verify(saved)
    if record:
        OUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert saved == result
    print("Covered", result["covered"], "by", result["deadline"])
    print("Unresolved layouts", len(result["open"]), "positions", sum(map(len, result["open"].values())))


if __name__ == "__main__":
    main()
