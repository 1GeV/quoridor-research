"""Verify protected approaches to d3 across the first-reply menus."""
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
APPROACH = run_path(str(HERE / "246-verify-d5-three-blockers-adaptive-entry.py"))
BASE = APPROACH["BASE"]
ACTIONS, CELL, REPLAY, GRAPH, RULES, load = (
    BASE[key] for key in ("ACTIONS", "CELL", "REPLAY", "GRAPH", "RULES", "load")
)
OUT = HERE / "248-d5-western-gateway-entries-check.json"
D3 = CELL("d3")
TARGETS = (D3,)


def verify(saved=None):
    source = load("247-d5-western-gateway-check.json")
    history = source["history"]
    first = ACTIONS(REPLAY(history))
    cases = {}
    for wall, prior in source["cases"].items():
        east = set(map(CELL, prior["east"]))
        state = first[wall]
        a_moves = ACTIONS(state)
        choices = {label: a_moves[label] for label in APPROACH["CANDIDATES"][wall] if label in a_moves}
        covers = {}
        for label, after in choices.items():
            menu = ACTIONS(after)
            routes = {}
            if saved is None:
                for reply, child in sorted(menu.items()):
                    if not isinstance(child, tuple):
                        continue
                    path, _ = BASE["find_path"](child, TARGETS)
                    if path is None:
                        continue
                    named = " ".join(BASE["NAME"](square) for square in path)
                    routes[reply] = named
            else:
                routes = saved["cases"][wall][label]["routes"]
            projections = {}
            for reply, route in routes.items():
                child = menu[reply]
                path = GRAPH["path_cells"](route)
                before = BASE["check"](child, path, TARGETS)
                # On the next B turn, A occupies d3. This envelope checks
                # survival to the A turn on which the gateway lemma applies.
                b_after = GRAPH["project"](set(map(CELL, before)), D3, RULES["closed"](child[4]))
                if any(b[1] == 1 for b in b_after):
                    continue
                projections[reply] = {
                    "half_turn_at_d3": 43 + 2 * (len(path) - 1),
                    "defenders_after_B": sorted(map(BASE["NAME"], b_after)),
                    "defenders_still_east": b_after <= east,
                }
            routes = {reply: routes[reply] for reply in projections}
            covers[label] = {"reply_count": len(menu), "routes": routes,
                             "d3_A_turn": projections, "remaining": sorted(menu.keys() - routes.keys())}
        cases[wall] = covers
    return {"history": history, "cases": cases}


def main():
    assert not sys.flags.optimize
    record = sys.argv[1:] == ["--record"]
    assert record or not sys.argv[1:]
    saved = None if record else load(OUT.name)
    result = verify(saved)
    if record:
        OUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert saved == result
    for wall, rows in result["cases"].items():
        print(wall, {action: (len(row["routes"]), row["reply_count"]) for action, row in rows.items()})
        best = max(rows, key=lambda action: len(rows[action]["routes"]))
        if len(rows[best]["remaining"]) <= 15:
            print("Open after", best, rows[best]["remaining"])


if __name__ == "__main__":
    main()
