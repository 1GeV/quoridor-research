"""Count the far arrivals covered by the one-guard split."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
COUNT = run_path(str(HERE / "223-verify-d5-far-guard-pair-coverage.py"))
RULES, REPLAY, CELL, NAME, load, GRAPH, BITS = (
    COUNT[key] for key in ("RULES", "REPLAY", "CELL", "NAME", "load", "GRAPH", "BITS")
)
OUT = HERE / "228-d5-far-one-guard-coverage-check.json"
GUARDS = ("Ha7", "Hb8")


def compose(extension=None):
    templates = load("227-d5-far-one-guard-policies.json") if extension is None else extension["single"]
    prior = load(COUNT["OUT"].name)
    complete_va7 = (load("226-d5-far-va7-vb5-repairs-check.json") if extension is None
                    else extension["Va7_Vb5"])
    assert not complete_va7["open"]
    assert templates["history"] == prior["history"] == complete_va7["history"]
    ref = REPLAY(prior["history"] + ["g5", "Vd3"])[4]
    slots = {o + NAME((x,y)): (o, x, y) for (o, x, y), _ in RULES["wall_layouts"](ref)}
    edges = {label: RULES["rules"]["EDGES"][slot] for label, slot in slots.items()}
    masks = {label: BITS["deletion_masks"](deleted) for label, deleted in edges.items()}
    components = BITS["make_components"](RULES["closed"](ref), edges)
    start = CELL("c5")
    defender_labels = ("g8", "h7", "i6") if extension is None else extension["paired"]["defender_layers"][0]
    defs = set(map(CELL, defender_labels))
    bit = lambda square: 1 << BITS["square_index"](square)
    start_mask = bit(start)
    prep_compat = {w: {other for other in slots if other != w and
                        RULES["compatible"](slots[other], (slots[w],))}
                   for w in slots}
    catalog = []
    already_present_tests = {}
    for tag, routes in sorted(templates["templates"].items()):
        *core, guard = tag.split("/")
        reference = ref
        for w in (*core, guard):
            reference = GRAPH["add_wall"](reference, w)
        for route in routes:
            path = GRAPH["path_cells"](route)
            east, north = BITS["deletion_masks"](GRAPH["path_edges"](path))
            try:
                GRAPH["verify_finish"](reference, path, defs, b_has_walls=True)
            except AssertionError:
                may_already_be_present = False
            else:
                may_already_be_present = True
            already_present_tests[tag] = may_already_be_present
            catalog.append((tag, frozenset(core), guard, east, north, may_already_be_present))

    counts, uses, unresolved = Counter(), Counter(), Counter()
    residual_layouts = {}
    for w in sorted(slots):
        for u in sorted(q for q in prep_compat[w] if q > w):
            for v in sorted(q for q in prep_compat[w] & prep_compat[u] if q > u):
                triple = (w, u, v)
                up, down = components(triple)
                if not up & start_mask:
                    continue
                eligible = down & sum(map(bit, defs))
                total = eligible.bit_count()
                if not total:
                    continue
                counts["legal_positions"] += total
                wall_set = frozenset(triple)
                if all(g in wall_set or wall_set <= prep_compat[g] for g in GUARDS):
                    guarded = tuple(sorted(wall_set | set(GUARDS)))
                    a_goals, b_goals = components(guarded)
                    if a_goals & start_mask:
                        saved = eligible & b_goals
                        counts["paired_guards"] += saved.bit_count()
                        eligible ^= saved
                if not eligible:
                    continue
                if "Va7" in wall_set:
                    counts["Va7_family"] += eligible.bit_count()
                    continue
                east = masks[w][0] | masks[u][0] | masks[v][0]
                north = masks[w][1] | masks[u][1] | masks[v][1]
                for tag, core, guard, route_east, route_north, already in catalog:
                    if not core <= wall_set or route_east & east or route_north & north:
                        continue
                    if guard in wall_set:
                        if already:
                            counts["one_guard"] += eligible.bit_count()
                            uses[tag] += eligible.bit_count()
                            eligible = 0
                            break
                    elif wall_set <= prep_compat[guard]:
                        after_guard = tuple(sorted((*triple, guard)))
                        a_goals, b_goals = components(after_guard)
                        if a_goals & start_mask:
                            saved = eligible & b_goals
                            counts["one_guard"] += saved.bit_count()
                            uses[tag] += saved.bit_count()
                            eligible ^= saved
                            if not eligible:
                                break
                if eligible:
                    counts["open_positions"] += eligible.bit_count()
                    residual_layouts["/".join(triple)] = sorted(NAME(q) for q in defs if eligible & bit(q))
                    obstruction = tuple(wall for wall in triple if wall in prior["guard_incompatibilities"]
                                        or wall in ("Hc7", "Va8", "Vb7"))
                    if {"Hc5","Vb6"} <= wall_set:
                        obstruction += ("Hc5/Vb6",)
                    assert obstruction
                    unresolved["/".join(obstruction)] += eligible.bit_count()
    if extension is None:
        assert counts["legal_positions"] == prior["counts"]["legal_positions"]
        assert counts["paired_guards"] == prior["counts"]["covered"]
    return {"history": prior["history"], "counts": dict(counts),
            "one_guard_assignments": dict(sorted(uses.items())),
            "templates_when_already_present": already_present_tests,
            "remaining_by_obstruction": dict(sorted(unresolved.items())),
            "residual_layouts": residual_layouts}


def main():
    assert sys.flags.optimize == 0
    result = compose()
    if sys.argv[1:] == ["--record"]:
        OUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert not sys.argv[1:] and load(OUT.name) == result
    print(result["counts"])
    print("One-guard methods", result["one_guard_assignments"])
    print("Remaining single cores", {k: n for k, n in result["remaining_by_obstruction"].items()
                                     if "/" not in k})


if __name__ == "__main__":
    main()
