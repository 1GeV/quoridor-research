"""Check short protected routes from the blocked retreat and Ha8 pivots."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
BASE = run_path(str(HERE / "224-verify-d5-far-obstruction-routes.py"))
BITS = run_path(str(HERE / "slice-bit-route-components.py"))
GRAPH, RULES, CELL, NAME, REPLAY, load = (
    BASE[key] for key in ("GRAPH", "RULES", "CELL", "NAME", "REPLAY", "load")
)
OUT = HERE / "240-d5-two-spend-special-pivot-routes-check.json"
ROOTS = {"b5/Vb4": ("b5", ("Vb4",)), "b5/Vb5": ("b5", ("Vb5",)),
         "Ha8/Vb5": ("c5", ("Ha8", "Vb5"))}


def legal_template(reference, pivot, prep, path, defenders):
    assert path[0] == pivot
    assert not RULES["closed"](reference) & GRAPH["path_edges"](path)
    if prep is not None:
        GRAPH["check_cuts"](reference, GRAPH["path_edges"](path), pivot, defenders)
        defenders = GRAPH["project"](defenders, pivot, RULES["closed"](reference))
    GRAPH["verify_finish"](reference, path, defenders, b_has_walls=True)
    return 2 * len(path) - 3 + 2 * bool(prep)


def verify(saved=None, source=None, roots=None):
    usual = source is None
    if usual:
        source = load("238-d5-two-spend-wall-exits-check.json")
    if roots is None:
        roots = ROOTS
    reference = REPLAY(source["history"] + ["g5", "Vd3"])[4]
    defender = set(map(CELL, ("h8", "i7")))
    templates = {} if saved is None else saved["templates"]
    slots = {o + NAME((x,y)): (o,x,y) for (o,x,y), _ in RULES["wall_layouts"](reference)}
    deletions = {label: RULES["rules"]["EDGES"][slot] for label, slot in slots.items()}
    masks = {label: BITS["deletion_masks"](edges) for label, edges in deletions.items()}
    components = BITS["make_components"](RULES["closed"](reference), deletions)
    bit = lambda name: 1 << BITS["square_index"](CELL(name))
    compiled = {}
    for tag, (square, walls) in roots.items():
        pivot = CELL(square)
        if saved is None:
            templates[tag] = []
        catalog = []
        for prep in BASE["PREPARATIONS"]:
            board = BASE["reference_layout"](reference, "/".join(walls), prep)
            if board is None or pivot not in RULES["goal_component"](board, 9):
                continue
            if saved is None:
                candidates = BASE["PROBE"]["candidates"](pivot, board, 11)
                for path in sorted(candidates, key=lambda p: (len(p), p)):
                    try:
                        rank = legal_template(board, pivot, prep, path, defender)
                    except AssertionError:
                        continue
                    templates[tag].append({"prep": prep, "route": " ".join(map(NAME,path)), "rank": rank})
            for plan in templates[tag]:
                if plan["prep"] != prep:
                    continue
                path = GRAPH["path_cells"](plan["route"])
                assert legal_template(board, pivot, prep, path, defender) == plan["rank"]
                east, north = BITS["deletion_masks"](GRAPH["path_edges"](path))
                try:
                    GRAPH["verify_finish"](board, path, defender, b_has_walls=True)
                except AssertionError:
                    when_present = False
                else:
                    when_present = True
                catalog.append((plan["rank"], prep, east, north, when_present))
        compiled[tag] = sorted(catalog, key=lambda row: row[0])
    available = {label: {other for other in slots if other != label and
                        RULES["compatible"](slots[other], (slots[label],))} for label in slots}
    counts, open_cases = Counter(), []
    bound = 0
    for key in source["residual"]:
        phase, b, *walls = key.split("/")
        if phase == "c6":
            continue
        tag_prefix = phase + "/" + ("Vb4" if "Vb4" in walls else "Vb5")
        assert set(ROOTS[tag_prefix][1]) <= set(walls)
        a = ROOTS[tag_prefix][0]
        removed = (0, 0)
        for label in walls:
            east, north = masks[label]
            removed = removed[0] | east, removed[1] | north
        cores = (tag for tag, (_, required) in roots.items() if tag.startswith(tag_prefix)
                 and set(required) <= set(walls))
        matches = sorted(((rank, tag, prep, east, north, already) for tag in cores
                          for rank, prep, east, north, already in compiled[tag]),
                         key=lambda row: row[0])
        for rank, tag, prep, east, north, already in matches:
            if east & removed[0] or north & removed[1]:
                continue
            if prep in walls:
                if not already:
                    continue
            elif prep is not None:
                if not all(w in available[prep] for w in walls):
                    continue
                upper, lower = components(tuple(sorted((*walls, prep))))
                if not (upper & bit(a) and lower & bit(b)):
                    continue
            bound = max(bound, 56 + rank)
            counts[tag] += 1
            break
        else:
            open_cases.append(key)
    omitted = 148 if usual else 0
    assert sum(counts.values()) + len(open_cases) == len(source["residual"]) - omitted
    return {"history": source["history"], "templates": templates, "covered": dict(counts),
            "deadline": bound, "open": open_cases}


def main():
    assert sys.flags.optimize == 0
    record = sys.argv[1:] == ["--record"]
    assert record or not sys.argv[1:]
    old = None if record else load(OUT.name)
    result = verify(old)
    if record:
        OUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert result == old
    print("Templates", {k:len(v) for k,v in result["templates"].items()})
    print("Covered", result["covered"], "deadline", result["deadline"],
          "open", dict(Counter(key.split("/")[0] for key in result["open"])))


if __name__ == "__main__":
    main()
