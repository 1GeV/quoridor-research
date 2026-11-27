"""Check an adaptive b5 transfer when B cuts e5–e4 with He4."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
ENTRY = run_path(str(HERE / "193-verify-ve3-route-entrance.py"))
GRAPH, ACTIONS, CELL, REPLAY, load = (
    ENTRY[key] for key in ("GRAPH", "ACTIONS", "CELL", "REPLAY", "load")
)
OUT = HERE / "197-ve3-he4-switch-check.json"


def verify():
    frontier = load(ENTRY["OUT"].name)
    prefix = frontier["history"]
    root = REPLAY(prefix)
    assert len(prefix) == 43 and root[:4] == (CELL("d5"), CELL("g4"), 1, (3, 3))
    routes = {}
    for reply, start in sorted(ACTIONS(root).items()):
        e5 = ACTIONS(start).get("e5")
        if e5 is None:
            continue
        he4 = ACTIONS(e5).get("He4")
        if he4 is None:
            continue
        assert he4[:4] == (CELL("e5"), start[1], 0, (3, start[3][1] - 1))
        assert "e4" not in ACTIONS(he4)
        normal_route = "d5 e5 " + ENTRY["SUFFIX"]
        detour_route = "e5 d5 d4 " + ENTRY["SUFFIX"]
        normal = ENTRY["inspect"](start, GRAPH["path_cells"](normal_route),
                                  first_reply_excluded=("He4",))
        detour = ENTRY["inspect"](he4, GRAPH["path_cells"](detour_route), start_half_turn=46)
        routes[reply] = {"normal": normal, "detour": detour}
    covered = [reply for reply, plans in routes.items()
               if all("arrival" in test for test in plans.values())]
    counts = Counter(plans["detour"].get("reason", "covered") for plans in routes.values())
    return {"history": prefix, "normal_route": normal_route, "detour_route": detour_route,
            "tested": routes, "covered": covered, "detour_counts": dict(counts)}


def main():
    assert sys.flags.optimize == 0
    result = verify()
    if sys.argv[1:] == ["--record"]:
        OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    else:
        assert not sys.argv[1:] and load(OUT.name) == result
    print("Covered", len(result["covered"]), "of", len(result["tested"]), "He4 attack histories")
    print(result["detour_counts"])
    print("Open", {reply: plans for reply, plans in result["tested"].items()
                   if reply not in result["covered"]})


if __name__ == "__main__":
    main()
