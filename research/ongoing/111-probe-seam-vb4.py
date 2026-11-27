"""Local bounded probe of the early V(b,4) seam arrival."""
from pathlib import Path
from runpy import run_path
from functools import lru_cache
from collections import defaultdict
HERE = Path(__file__).resolve().parent
R = run_path(str(HERE / "110-verify-seam-vb5-west-detour.py"))
Q = R["TRANSFER"]
G = R["GRAPH"]
F = R["RULES"]
CELL, NAME = R["CELL"], R["NAME"]
PREFIX = Q["GRAPH"]["SEAM"]["AUDIT"]["BASE"]["LOAD"]("99-d5-seam-check.json")["history"] + ["Vc4", "Vd3"]
LAYOUTS = {label: (layout, defenders) for label, layout, defenders in Q["arrival_families"](PREFIX)}
GUARDS = ("Va7", "Ha8", "Vb8", "Ha7", "Hb7", "Hb8", "Hc7", "Hc5", "Vb7", "Vb6", "Vb4", "Vb5",
          "Va8", "Vb3", "Hb4")
ROUTES = run_path(str(HERE / "93-check-b6-left-bypasses.py"))["ROUTES"]


def replies(a, layout, defenders):
    for slot, trial in F["wall_layouts"](layout):
        if a in F["goal_component"](trial, 9) and (possible := defenders & F["goal_component"](trial, 1)):
            yield slot[0] + NAME(slot[1:]), trial, possible
    yield "pawn", layout, G["project"](defenders, a, F["closed"](layout))


def wall(a, layout, defenders, name):
    if not F["compatible"](G["WALL"](name), layout):
        return None
    trial = G["add_wall"](layout, name)
    if a not in F["goal_component"](trial, 9) or not defenders <= F["goal_component"](trial, 1):
        return None
    return trial


@lru_cache(maxsize=2048)
def candidates(a, layout, cap):
    return sorted(ROUTES(a, F["closed"](layout), cap), key=len)


@lru_cache(maxsize=10000)
def finish(a, layout, defenders, cap=7):
    def verification(ref, near, path, own_wall):
        try:
            if own_wall:
                G["check_cuts"](ref, G["path_edges"](path), a, defenders)
            G["verify_finish"](ref, path, near, True)
        except AssertionError:
            return None
        return own_wall, " ".join(map(NAME, path))

    for path in candidates(a, layout, cap):
        valid = verification(layout, defenders, path, None)
        if valid:
            return valid
    for name in GUARDS:
        trial = wall(a, layout, defenders, name)
        if trial is None:
            continue
        near = G["project"](defenders, a, F["closed"](trial))
        for path in candidates(a, trial, cap - 1):
            valid = verification(trial, near, path, name)
            if valid:
                return valid
    return None


def main():
    base, defenders = LAYOUTS["Vb4"]
    a = CELL("c6")
    opening = {label: (layout, possible) for label, layout, possible in replies(a, base, defenders)}
    for label in ("Vb6", "Hb8", "pawn", "Vd5", "Hc3", "Hc5"):
        layout, possible = opening[label]
        second = CELL("c7") if label == "Vb6" else CELL("b6")
        results = defaultdict(list)
        if second in possible or second not in G["neighbors"](a, F["closed"](layout)):
            print(label, "second move unavailable")
            continue
        for action, trial, more in replies(second, layout, possible):
            choice = finish(second, trial, frozenset(more))
            results[choice].append(action)
        print(label, {str(k): (len(v), v[:6]) for k, v in results.items()}, flush=True)


if __name__ == "__main__":
    main()

