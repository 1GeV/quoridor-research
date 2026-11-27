"""Project and certify the full He4 detour after all four initial B pawn replies."""
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
BASE = run_path(str(HERE / "198-verify-ve3-two-entrance-finishes.py"))
ACTIONS, REPLAY, GRAPH, CELL, NAME, load = (
    BASE[key] for key in ("ACTIONS", "REPLAY", "GRAPH", "CELL", "NAME", "load")
)
OUT = HERE / "202-ve3-pawn-first-he4-check.json"


def verify(saved=None):
    entrance = load("197-ve3-he4-switch-check.json")
    history = entrance["history"]
    root = REPLAY(history)
    menu = ACTIONS(root)
    path = GRAPH["path_cells"](entrance["detour_route"])
    starts, merged = {}, {0: set(), 1: set(), 2: set()}
    reference = menu["He4"][4]
    for pawn in ("f4", "g3", "g5", "h4"):
        start = ACTIONS(ACTIONS(menu[pawn])["e5"])["He4"]
        assert start[:4] == (CELL("e5"), CELL(pawn), 0, (3, 2))
        assert start[4] == reference
        checked = BASE["ENTRY"]["inspect"](start, path, start_half_turn=46)
        assert checked == entrance["tested"][pawn]["detour"] and checked["half_turn"] == 63
        envelopes = BASE["EXIT"]["envelopes"](reference, path, start[1], budget=2)
        starts[pawn] = {str(spent): sorted(map(NAME, sq)) for spent, sq in envelopes.items()}
        for spent, squares in envelopes.items():
            merged[spent].update(squares)
    rows = {str(spent): sorted(map(NAME, sq)) for spent, sq in merged.items()}
    print("Projection layer sizes", {k: len(v) for k, v in rows.items()}, flush=True)

    sprint = {} if saved is None else saved["spent_tree"]
    spent_deadline = 64 + BASE["EXIT"]["CORRIDOR"]["route_tree"](
        reference, merged[2], 2, sprint, saved is None)
    check = BASE["FINISH"]["two_wall_finish"](reference, rows, 64,
                                               None if saved is None else saved["live"], 20)
    complete = not check["zero_spent_open"] and not check["one_spent_pawn_targets_open"]
    complete &= "last_wall_finish_by" in check
    deadline = max(spent_deadline, *check["absolute_deadlines"].values(),
                   check.get("last_wall_finish_by", 0)) if complete else None
    return {"history": history, "by_first_pawn": starts, "projection": rows, "live": check,
            "spent_tree": sprint, "spent_deadline": spent_deadline, "complete_deadline": deadline}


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
    print("Complete deadline", result["complete_deadline"], "spent", result["spent_deadline"])
    print("Open", result["live"]["zero_spent_open"], result["live"]["one_spent_pawn_targets_open"])


if __name__ == "__main__":
    main()
