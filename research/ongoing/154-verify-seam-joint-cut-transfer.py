"""Transfer the exceptional c4 policy to three early walls."""
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
PRIOR = run_path(str(HERE / "153-verify-seam-vb5-ha8-transfer.py"))
GRAPH, RULES, CELL, NAME, REPLAY, load = (
    PRIOR[key] for key in ("GRAPH", "RULES", "CELL", "NAME", "REPLAY", "load")
)
CORE = PRIOR["CORE"]
OUTPUT = HERE / "154-seam-joint-cut-transfer-check.json"


def main():
    assert sys.flags.optimize == 0
    data = load(PRIOR["OUTPUT"].name)
    inherited = load("117-seam-four-two-wall-wins-check.json")
    assert data["prefix"] == inherited["prefix"]
    assert inherited["uniform_deadline"] == 87
    assert inherited["immediate_wall_reply_counts"]["Hc5/Vb4"] == 76
    start = REPLAY(data["prefix"])
    reference = start[4]
    pair = ("Hc5", "Vb4")
    pair_board = CORE["board_with"](reference, pair)
    pivot = CELL("c4")
    assert GRAPH["neighbors"](CELL("c5"), RULES["closed"](pair_board)) == {pivot}
    closed = RULES["closed"](reference)
    layer = {start[1]}
    for _ in range(3):
        layer = {q for b in layer for q in GRAPH["neighbors"](b, closed)}
    assert len(layer) == 11
    assert not layer & ({pivot} | GRAPH["neighbors"](pivot, RULES["closed"](pair_board)))

    generate = sys.argv[1:] == ["--generate"]
    if generate:
        records = {}
    else:
        assert not sys.argv[1:]
        saved = load(OUTPUT.name)
        records = saved["last_wall_nodes"]
    wall_deadline = PRIOR["final_wall_tree"](reference, layer, records, generate,
                                             pivot=pivot, initial_walls=pair, wall_limit=4)
    assert wall_deadline == 77 and len(records) == 8
    result = {"prefix": data["prefix"], "last_wall_nodes": records,
              "pawn_reply_deadline": 87, "last_wall_reply_deadline": wall_deadline,
              "deadline": max(87, wall_deadline)}
    if generate:
        OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    else:
        assert saved == result
    print("Three early walls including H(c,5) and V(b,4): verified deadline 87.")
    print("Last-wall deadline", wall_deadline, "reference nodes", len(records))


if __name__ == "__main__":
    main()
