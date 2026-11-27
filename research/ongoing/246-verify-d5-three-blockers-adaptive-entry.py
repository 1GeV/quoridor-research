"""Enumerate one-ply adaptive route entries for the three blockers."""
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
BASE = run_path(str(HERE / "245-verify-d5-three-blockers-approach.py"))
GRAPH, ACTIONS, RULES, REPLAY, CELL, NAME, load = (
    BASE[key] for key in ("GRAPH", "ACTIONS", "RULES", "REPLAY", "CELL", "NAME", "load"))
OUT = HERE / "246-d5-three-blockers-adaptive-entry-check.json"
# Each candidate row has its own universal B menu.
CANDIDATES = {
    "Hd3": ("d4", "d6", "e5", "Ve4", "Vd5", "Vd6", "Hc5"),
    "Hd4": ("d6", "e5", "Hc3", "He3", "Vd5", "Ve4", "Hc5"),
    "Vd4": ("d4", "d6", "Ve3", "Hc3", "He3", "Ve4", "Hc5"),
}


def verify(saved=None):
    tasks = load("244-d5-wall-first-stock-transfer-check.json")
    history = tasks["history"]
    root = REPLAY(history)
    assert set(tasks["open"]) == CANDIDATES.keys()
    verdicts = {}
    for wall, candidates in CANDIDATES.items():
        after_wall = ACTIONS(root)[wall]
        choices = ACTIONS(after_wall)
        for choice in candidates:
            if choice not in choices:
                continue
            menu = ACTIONS(choices[choice])
            route_menu = {} if saved is None else saved["cases"][wall][choice]["routes"]
            if saved is None:
                for reply, state in sorted(menu.items()):
                    if not isinstance(state, tuple):
                        continue
                    path, _ = BASE["find_path"](state)
                    if path:
                        route_menu[reply] = " ".join(map(NAME, path))
            projection = {}
            for reply, route in route_menu.items():
                path = GRAPH["path_cells"](route)
                projection[reply] = BASE["check"](menu[reply], path)
            old = verdicts.setdefault(wall, {})
            old[choice] = {"replies": len(menu), "routes": route_menu,
                           "endpoints": projection, "open": sorted(menu.keys() - route_menu.keys())}
    return {"history": history, "cases": verdicts}


def main():
    assert not sys.flags.optimize
    record = sys.argv[1:] == ["--record"]
    assert record or not sys.argv[1:]
    saved = None if record else load(OUT.name)
    result = verify(saved)
    if record:
        OUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert result == saved
    for wall, plans in result["cases"].items():
        for action, data in plans.items():
            print(wall, action, len(data["routes"]), "/", data["replies"],
                  data["open"] if len(data["open"]) <= 15 else "", flush=True)


if __name__ == "__main__":
    main()
