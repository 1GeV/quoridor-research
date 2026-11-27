"""Verify the protected two-edge corridor and a counterline to a quick west crossing."""
from collections import Counter
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
TRANSFER = run_path(str(HERE / "130-verify-vc7-d6-partial.py"))
ACTIONS, REPLAY, CELL = (TRANSFER[key] for key in ("ACTIONS", "REPLAY", "CELL"))
PROBE = TRANSFER["OLDER"]["PROBE"]
RULES, GRAPH, NAME = PROBE["F"], PROBE["G"], PROBE["NAME"]
WALL_EDGES = RULES["rules"]["EDGES"]
EAST = {(column, row) for column in range(4, 10) for row in range(3, 9)}
D3, D4, D5, D6, C4 = map(CELL, ("d3", "d4", "d5", "d6", "c4"))
OUT = HERE / "132-vc7-d6-lower-fork-check.json"


def pawn_moves(state):
    a, b, _, _, layout = state
    return set(RULES["movable"](a, b, RULES["closed"](layout)))


def main():
    assert not sys.flags.optimize
    previous = json.loads(TRANSFER["OUTPUT"].read_text(encoding="utf-8"))
    prefix = previous["history"] + ["Vc5"]
    root = REPLAY(prefix)
    assert len(prefix) == 48 and root[:4] == (D6, C4, 0, (4, 4))
    placed = ACTIONS(root)["Vd5"]
    assert len(prefix) + 1 == 49 and placed[:4] == (D6, C4, 1, (3, 4))
    reference = placed[4]
    closed = RULES["closed"](reference)
    boundary = {GRAPH["EDGE"](p, q) for p in EAST for q in GRAPH["neighbors"](p, closed) - EAST}
    assert boundary == {GRAPH["EDGE"](CELL("d3"), CELL("c3")), GRAPH["EDGE"](D4, C4)}
    assert GRAPH["neighbors"](D6, closed) == {D5}
    assert GRAPH["neighbors"](D5, closed) == {D4, D6}
    edge = GRAPH["EDGE"](D4, C4)
    compatible_attackers = [slot for slot, _ in RULES["wall_layouts"](reference)
                            if edge in WALL_EDGES[slot]]
    assert compatible_attackers == [GRAPH["WALL"]("Vc3")]
    assert edge in WALL_EDGES[GRAPH["WALL"]("Vc3")] and boundary <= WALL_EDGES[GRAPH["WALL"]("Vc3")]

    responses = Counter()
    first = ACTIONS(placed)
    assert len(first) == 82
    for child in first.values():
        assert isinstance(child, tuple) and pawn_moves(child) == {D5}
        _, b, _, reserves, layout = child
        after_d5 = (D5, b, 1, reserves, layout)
        for after_defense in ACTIONS(after_d5).values():
            assert isinstance(after_defense, tuple)
            moves = pawn_moves(after_defense)
            chosen = next((square for square in (C4, D3, D4) if square in moves), None)
            assert chosen is not None
            responses[NAME(chosen)] += 1

    obstruction = prefix + ["Vd5", "Vb4", "d5", "Hc3", "d4", "Hc4"]
    delayed = REPLAY(obstruction)
    assert len(obstruction) == 54 and delayed[:4] == (D4, C4, 0, (3, 1))
    legal_pawns = pawn_moves(delayed)
    assert legal_pawns and legal_pawns <= EAST

    # With B keeping c4, a pawn-only policy crossing in three steps would have
    # to play these two initial steps. Those steps are forced to make progress.
    assert pawn_moves(REPLAY(obstruction[:50])) == {D5}
    assert pawn_moves(REPLAY(obstruction[:52])) == {D4, D6}
    result = {"prefix_through_cut": prefix, "A_wall": "Vd5", "first_B_replies": len(first),
              "projected_third_A_destinations": dict(responses), "exact_counterline": obstruction,
              "A_pawn_destinations_after_counterline": sorted(map(NAME, legal_pawns))}
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if "line" not in key and "prefix" not in key},
                     indent=2))


if __name__ == "__main__":
    main()

