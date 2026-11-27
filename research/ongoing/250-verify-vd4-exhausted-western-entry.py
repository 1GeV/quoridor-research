"""Verify zero-defender-stock finishes for the Stage 249 western entries."""
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
ENTRY = run_path(str(HERE / "249-verify-vd4-locked-western-entry.py"))
FINISH = run_path(str(HERE / "176-verify-d6-hc3-b5-corridor.py"))
ACTIONS, CELL, REPLAY, GRAPH, load = (
    ENTRY[key] for key in ("ACTIONS", "CELL", "REPLAY", "GRAPH", "load")
)
OUT = HERE / "250-vd4-exhausted-western-entry-check.json"
RANK_CAP = 17
RANK_STATE_CAP = 50000


def verify(saved=None):
    entries = load("249-vd4-locked-western-entry-check.json")
    history = entries["history"]
    after_vd4 = ACTIONS(REPLAY(history))["Vd4"]
    results = {}
    for setup, entry in entries["cases"].items():
        assert entry == ENTRY["verify_setup"](after_vd4, setup)
        state = ACTIONS(after_vd4)[setup]
        assert state[3] == (3, 3)
        for branch, endpoint in entry["endpoints"].items():
            reference = state[4]
            early_unknown = state[3][1]
            if branch == "with_Hc3":
                reference = GRAPH["add_wall"](reference, "Hc3")
                early_unknown -= 1
            pivot = CELL(endpoint["A"])
            defenders = set(map(CELL, endpoint["B_by_spends_since_setup"]["3"]))
            key = setup + "/" + branch
            if saved is not None and key not in saved["cases"]:
                continue
            records = {} if saved is None else saved["cases"][key]["route_tree"]
            rank = FINISH["TOOLS"]["RANK"]
            rank.cache_clear()
            try:
                bound = FINISH["route_tree"](reference, defenders, early_unknown, records,
                                             saved is None, early_unknown, pivot,
                                             pawn_rank_cap=RANK_CAP)
                assert rank.cache_info().misses <= RANK_STATE_CAP
            except (AssertionError, RuntimeError) as error:
                assert saved is None
                print("Unproved", key, repr(error), rank.cache_info().misses, flush=True)
                continue
            results[key] = {"route_tree": records, "reference_nodes": len(records),
                            "bounded_pawn_states": rank.cache_info().misses,
                            "deadline": endpoint["A_to_move_after"] + bound}
    return {"history": history, "B_remaining": 0, "rank_cap": RANK_CAP, "cases": results}


def main():
    assert not sys.flags.optimize
    record = sys.argv[1:] == ["--record"]
    assert record or not sys.argv[1:]
    saved = None if record else load(OUT.name)
    report = verify(saved)
    if record:
        OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    else:
        assert saved == report
    for key, result in report["cases"].items():
        print(key, result["deadline"], result["reference_nodes"],
              result["bounded_pawn_states"])


if __name__ == "__main__":
    main()
