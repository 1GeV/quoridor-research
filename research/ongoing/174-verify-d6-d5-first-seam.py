"""Check the early seam when A moves to d5 before placing V(d,3)."""
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
PREVIOUS = run_path(str(HERE / "172-verify-d6-commutation-seam.py"))
ACTIONS, CELL, REPLAY, load, pawn, RULES, GRAPH = (
    PREVIOUS[key] for key in ("ACTIONS", "CELL", "REPLAY", "load", "pawn", "RULES", "GRAPH")
)
NAME = PREVIOUS["PREVIOUS"]["OLD"]["NAME"]
OUTPUT = HERE / "174-d6-d5-first-seam-check.json"
DIRECT = "d5 d4 d3 c3 c4 c5"
OBSTRUCTIONS = ("Hc3", "Hd3", "Hd4", "Vd4")


def check_approach(state, route):
    """Return B square envelopes for an ordinary A approach to a nonterminal cell."""
    path = GRAPH["path_cells"](route)
    a, b, turn, stocks, layout = state
    assert a == path[0]
    assert all(point[1] != 9 for point in path)
    closed = RULES["closed"](layout)
    assert not closed & GRAPH["path_edges"](path)
    defenders = {b}
    layers = []
    for i, (here, dest) in enumerate(zip(path, path[1:])):
        assert here not in defenders
        if turn:
            if stocks[1]:
                GRAPH["check_cuts"](layout, GRAPH["path_edges"](path[i:]), here, defenders)
            defenders = GRAPH["project"](defenders, here, closed)
        assert dest not in defenders and all(q[1] > 1 for q in defenders)
        layers.append(sorted(map(NAME, defenders)))
        turn = 1
    return layers


def compose():
    prior = load("172-d6-commutation-seam-check.json")
    prefix = prior["prefix"] + ["Vc4", "d5"]
    start = REPLAY(prefix)
    assert len(prefix) == 41 and start[:4] == (CELL("d5"), CELL("g4"), 1, (4, 4))
    assert start[4] == REPLAY(prefix[:-1])[4]
    menu = ACTIONS(start)
    assert len(menu) == 89
    reports, blocked = {}, []
    for reply, state in sorted(menu.items()):
        if reply == "Vd3":
            assert state[:4] == (CELL("d5"), CELL("g4"), 0, (4, 3))
            reports[reply] = {"history": prefix + [reply],
                              "arrival_B_envelopes": check_approach(state, DIRECT),
                              "arrival": 51}
            continue
        child = ACTIONS(state).get("Vd3")
        if child is None:
            blocked.append(reply)
            continue
        assert child[0] == CELL("d5") and child[2] == 1 and child[3][0] == 3
        reports[reply] = {"history": prefix + [reply, "Vd3"],
                          "arrival_B_envelopes": check_approach(child, DIRECT),
                          "arrival": 53}
    assert blocked == list(OBSTRUCTIONS)
    assert len(reports) == 85
    assert set(prior["preemptive_seam"]["stop_d5"]) <= reports.keys()

    seam_data = load("100-d5-seam-transfer-check.json")
    seam = REPLAY(seam_data["history_before_A_repair"] + [seam_data["repair"]])
    assert REPLAY(reports["f4"]["history"]) == seam
    attack = prefix + ["Hc3", "Ve3", "Vd4"]
    attacked = REPLAY(attack)
    after_d4 = ACTIONS(attacked)["d4"]
    assert GRAPH["EDGE"](CELL("d4"), CELL("e4")) in RULES["closed"](after_d4[4])
    assert all(CELL("e4") not in RULES["movable"](CELL("d4"), response[1],
                                                RULES["closed"](response[4]))
               for response in ACTIONS(after_d4).values())
    return {"prefix": prefix, "approach": DIRECT.split(), "B_replies": sorted(menu),
            "protected_approaches": reports, "Vd3_blockers": blocked,
            "reaches_stage_156_after_f4": 91,
            "fixed_Ve3_d4_e4_counterexample": attack}


def main():
    assert sys.flags.optimize == 0
    result = compose()
    if sys.argv[1:] == ["--record"]:
        OUTPUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert not sys.argv[1:] and load(OUTPUT.name) == result
    print("Protected c5 approach after", len(result["protected_approaches"]),
          "of", len(result["B_replies"]), "replies.")
    print("Four Vd3 blockers", result["Vd3_blockers"])


if __name__ == "__main__":
    main()
