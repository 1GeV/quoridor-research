"""Independently check that both walls cutting c7–c8 are covered."""
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
CHECKER = run_path(str(HERE / "255-verify-vd4-hb7-near-policy.py"))
FAMILY = CHECKER["FAMILY"]
POCKET = FAMILY["POCKET"]
OUT = HERE / "256-vd4-hc7-policy-check.json"


def verify():
    source = FAMILY["load"]("256-vd4-hc7-policy.json")
    report = CHECKER["verify"](source, "Hc7")
    previous = FAMILY["load"]("254-vd4-hb7-repair-envelope-check.json")
    count, fixtures = FAMILY["fixtures"](previous["prefix"], "Hc7")
    assert count == len(fixtures) == 20
    board_candidates = set()
    for _, witness in fixtures.values():
        node = FAMILY["REPLAY"](witness[:-1])
        if board_candidates:
            assert node[4] in board_candidates
        board_candidates.add(node[4])
    board, = board_candidates
    edge = POCKET["GRAPH"]["path_edges"]((FAMILY["CELL"]("c7"), FAMILY["CELL"]("c8")))
    candidates = sorted(label for label, _ in POCKET["GRAPH"]["cut_trials"](board, edge))
    assert candidates == ["Hb7", "Hc7"]
    for state, _ in fixtures.values():
        strip = POCKET["restricted_component"](state[4], state[0])
        assert sorted(map(FAMILY["NAME"], strip)) == ["c6", "c7"]
    return {**report, "compatible_c7_c8_cutters": candidates, "arrivals_after_56": count}


def main():
    assert not sys.flags.optimize
    result = verify()
    if sys.argv[1:] == ["--record"]:
        OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    else:
        assert not sys.argv[1:] and result == FAMILY["load"](OUT.name)
    print({key: value for key, value in result.items() if key != "histories"})


if __name__ == "__main__":
    main()
