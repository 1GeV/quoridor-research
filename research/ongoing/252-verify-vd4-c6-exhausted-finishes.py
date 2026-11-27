"""Replay exhausted-defender finishes at the H(d,5) c6 frontier."""
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
ENTRY = run_path(str(HERE / "251-verify-vd4-sixth-rank-entry.py"))
FINISH = run_path(str(HERE / "176-verify-d6-hc3-b5-corridor.py"))
CELL, REPLAY, load = (ENTRY[key] for key in ("CELL", "REPLAY", "load"))
OUT = HERE / "252-vd4-c6-exhausted-finishes-check.json"
RANK_CAP = 27


def verify(saved=None):
    pre = load("251-vd4-sixth-rank-entry-check.json")
    assert pre == ENTRY["verify"]()
    assert pre["A_setup"] == "Hd5" and pre["B_reply"] == "Vd4"
    history = pre["history"]
    start = REPLAY(history + [pre["B_reply"], pre["A_setup"]])
    assert start[3] == (3, 3)
    endpoint = pre["cases"]["without_Hc3"]
    assert endpoint["A_square"] == "c6" and endpoint["A_to_move_after"] == 56
    pivot = CELL(endpoint["A_square"])
    defenders = set(map(CELL, endpoint["B_by_spends_since_setup"]["3"]))
    tree = {} if saved is None else saved["route_tree"]
    rank = FINISH["TOOLS"]["RANK"]
    bound = FINISH["route_tree"](start[4], defenders, 3, tree, saved is None, 3,
                                 pivot=pivot, pawn_rank_cap=RANK_CAP)
    return {"history": history, "A_setup": pre["A_setup"], "B_reply": pre["B_reply"],
            "B_remaining": 0, "route_tree": tree, "pawn_rank_cap": RANK_CAP,
            "deadline": endpoint["A_to_move_after"] + bound,
            "bounded_pawn_states": rank.cache_info().misses}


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
    print("Verified c6 with B out of walls by", report["deadline"],
          "with", len(report["route_tree"]), "reference nodes and",
          report["bounded_pawn_states"], "bounded pawn states.")


if __name__ == "__main__":
    main()
