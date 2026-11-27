"""Verify the two-pawn arrivals at c6 in the V(b,7) branch."""
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
POLICY = run_path(str(HERE / "frontier-vb7-c6-pawn-neighbors.py"))
REPLAY, LEGAL = (POLICY[key] for key in ("REPLAY", "LEGAL"))


def load(name):
    return json.loads((HERE / name).read_text("utf-8"))


def main():
    assert not sys.flags.optimize
    base = load("frontier-vb7-c8-funnel.json")["history"]
    arrived = {}
    for first, state in LEGAL(REPLAY(base)).items():
        if len(first) != 2:
            continue
        after_c7 = LEGAL(state)["c7"]
        for second, next_turn in LEGAL(after_c7).items():
            if len(second) != 2:
                continue
            c6 = LEGAL(next_turn)["c6"]
            assert c6 == REPLAY([*base, first, "c7", second, "c6"])
            arrived[first, second] = c6
    local = load("frontier-vb7-c6-pawn-neighbors.json")
    local.extend(load("frontier-vb7-c6-other-pawn-neighbors.json"))
    verified_roots = {}
    paths = {}
    for route in local:
        history = route["history"]
        approach = (history[-4], history[-2])
        assert history == [*base, approach[0], "c7", approach[1], "c6"]
        result = route["summary"]
        assert not result["uncovered"] and result["known"] == result["total"]
        state = arrived[approach]
        if state not in verified_roots:
            assert POLICY["verify"](route) == result
            verified_roots[state] = result["half_turn_bound"]
        paths[approach] = verified_roots[state]
    f4 = load("frontier-vb7-c6-contact-complete-check.json")
    assert f4["history"] == [*base, "g4", "c7", "f4", "c6"]
    assert f4["winner"] == "A" and f4["all_replies"] == len(LEGAL(arrived["g4", "f4"]))
    paths["g4", "f4"] = f4["half_turn_bound"]
    assert paths.keys() == arrived.keys()
    report = {"root_history": base, "paired_histories": len(arrived),
              "unique_positions": len(set(arrived.values())),
              "details": [{"B_pawn_moves": [first, second], "bound_from_c6": bound}
                          for (first, second), bound in sorted(paths.items())]}
    output = HERE / "frontier-vb7-c6-two-pawn-family-check.json"
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in report.items() if key not in ("details", "root_history")}))


if __name__ == "__main__":
    main()
