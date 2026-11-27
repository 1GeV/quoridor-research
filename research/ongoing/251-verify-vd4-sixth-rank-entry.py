"""Check the next staging squares after the universal H(d,5) approach."""
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
ENTRY = run_path(str(HERE / "249-verify-vd4-locked-western-entry.py"))
ACTIONS, CELL, REPLAY, GRAPH, RULES, load = (
    ENTRY[key] for key in ("ACTIONS", "CELL", "REPLAY", "GRAPH", "RULES", "load")
)
OUT = HERE / "251-vd4-sixth-rank-entry-check.json"
NORMAL = {"with_Hc3": "b6", "without_Hc3": "c6"}


def verify():
    previous = load("249-vd4-locked-western-entry-check.json")
    history = previous["history"]
    after_vd4 = ACTIONS(REPLAY(history))["Vd4"]
    setup = "Hd5"
    entry = ENTRY["verify_setup"](after_vd4, setup)
    assert entry == previous["cases"][setup]
    original = ACTIONS(after_vd4)[setup][4]
    cases = {}
    for mode, previous_endpoint in entry["endpoints"].items():
        start = CELL(previous_endpoint["A"])
        target = CELL(NORMAL[mode])
        reference = GRAPH["add_wall"](original, "Hc3") if mode == "with_Hc3" else original
        closed = RULES["closed"](reference)
        edges = GRAPH["path_edges"]((start, target))
        assert not closed & edges
        incoming = {int(k): set(map(CELL, row))
                    for k, row in previous_endpoint["B_by_spends_since_setup"].items()}
        for used, defenders in incoming.items():
            assert target not in defenders
            # Already-present cuts are impossible if either pawn loses
            # its required goal route at the current decision position.
            if used:
                GRAPH["check_cuts"](reference, edges, start, defenders)
        following = ENTRY["update_layers"](reference, incoming, target, 3)
        cases[mode] = {"A_square": NORMAL[mode],
                       "A_to_move_after": previous_endpoint["A_to_move_after"] + 2,
                       "B_by_spends_since_setup": ENTRY["encode"](following)}
    return {"history": history, "B_reply": "Vd4", "A_setup": setup, "cases": cases}


def main():
    assert not sys.flags.optimize
    result = verify()
    if sys.argv[1:] == ["--record"]:
        OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    else:
        assert not sys.argv[1:] and load(OUT.name) == result
    for mode, row in result["cases"].items():
        print(mode, row["A_square"], row["A_to_move_after"],
              {k: len(v) for k, v in row["B_by_spends_since_setup"].items()})



if __name__ == "__main__":
    main()
