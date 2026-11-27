"""Check the two protected routes after the west-roof pair during the seam approach."""
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
SEAM = run_path(str(HERE / "100-verify-d5-seam-transfer.py"))
ROOF = run_path(str(HERE / "91-b7-contact-projection.py"))
REF = SEAM["RULES"]
REPLAY = SEAM["REPLAY"]
CELL = SEAM["CELL"]
ACTIONS = SEAM["ACTIONS"]

SHORT = "c5 c6 c7 c8 b8 a8 a9"
LONG = "c5 b5 b6 b7 c7 c8 b8 a8 a9"


def main():
    assert not sys.flags.optimize
    audit = SEAM["AUDIT"]
    seam = audit["BASE"]["LOAD"]("100-d5-seam-transfer-check.json")
    approach = ["Vd3", "Ha7", "d4", "Hb8", "d3", "e4", "c3", "f4", "c4", "e4", "c5"]
    history = seam["history_before_A_repair"] + approach
    root = REPLAY(history)
    assert len(history) == 53
    assert root[:4] == (CELL("c5"), CELL("e4"), 1, (3, 2))

    proof = {}
    replies = ACTIONS(root)
    for reply, state in replies.items():
        assert isinstance(state, tuple)
        selected = LONG if reply == "Hc5" else SHORT
        cells = list(map(CELL, selected.split()))
        assert ROOF["verify_route"](state, cells), (reply, selected)
        proof[reply] = {"route": selected, "bound_after_reply": 2 * len(cells) - 3}

    assert len(replies) == 74 and set(proof) == set(replies)
    assert sum(plan["route"] == LONG for plan in proof.values()) == 1
    base = REPLAY(seam["history_before_A_repair"] + ["Vd3"])
    closed = REF["closed"](base[4])
    adjacency, edge = REF["NEIGHBORS"], REF["edge"]
    b_candidates = {base[1]}
    for _ in range(3):
        b_candidates = {q for p in b_candidates for q in adjacency[p] if edge(p, q) not in closed}
    assert b_candidates <= set(map(CELL, seam["final_B_squares"]))

    reports = {}
    for defender in b_candidates:
        fixture = root[0], defender, root[2], root[3], root[4]
        choices = ACTIONS(fixture)
        for action, child in choices.items():
            assert isinstance(child, tuple)
            cells = (LONG if action == "Hc5" else SHORT).split()
            assert ROOF["verify_route"](child, tuple(map(CELL, cells))), (defender, action)
        report = SEAM["NAME"](defender)
        reports[report] = len(choices)
    assert len(reports) == 11 and sum(reports.values()) == 820

    result = {"history": history, "position": ["c5", "e4", "B"], "stocks": [3, 2],
              "B_reply_counts_by_approach_endpoint": dict(sorted(reports.items())),
              "B_replies": len(replies), "policy": proof,
              "bound_from_B_turn": 1 + max(plan["bound_after_reply"] for plan in proof.values())}
    (HERE / "102-seam-west-roof-win-check.json").write_text(json.dumps(result, indent=2) + "\n",
                                                            encoding="utf-8")
    print("Verified", len(replies), "B replies with bound", result["bound_from_B_turn"])


if __name__ == "__main__":
    main()
