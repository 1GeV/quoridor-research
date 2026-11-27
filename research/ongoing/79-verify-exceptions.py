"""Replay the seven Stage 79 exceptions and verify the c8 policy obstructions."""
from collections import Counter
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
P = run_path(str(HERE / "79-verify-west-approach.py"))
F = run_path(str(HERE / "frontier-verify.py"))
R = P["R"]
actions = F["actions"]
identity = lambda *args: args
name = P["name"]
cell = P["cell"]
edge = P["edge"]
deleted = P["deleted"]
goal = P["goal"]

EXCEPTIONS = ("e3", "Hb7", "Hb8", "Hc7", "Va7", "Va8", "Vb7")


def main():
    rounds = P["prefix"]()
    start = (5, 1), (5, 9), 0, (10, 10), ()
    for pair in rounds:
        for move in pair:
            label = move if isinstance(move, str) else move[0] + chr(96 + move[1]) + str(move[2])
            start = dict(actions(start, identity))[label]
    a, b, turn, stock, layout = start
    assert (name(a), name(b), turn, stock) == ("c7", "d3", 0, (9, 7))
    after_attack = dict(actions(start, identity))["Hb2"]
    replies = dict(actions(after_attack, identity))
    assert len(replies) == 115
    assert set(EXCEPTIONS) <= set(replies)
    rows = []
    for reply in EXCEPTIONS:
        state = replies[reply]
        assert not isinstance(state, str)
        a, b, turn, stock, walls = state
        assert turn == 0 and stock == ((8, 7) if reply == "e3" else (8, 6))
        legal_a = dict(actions(state, identity))
        c8_legal = "c8" in legal_a
        direct_open = edge(cell("c8"), cell("c9")) not in deleted(walls)
        row = {"reply": reply, "stocks": list(stock),
               "c8Legal": c8_legal, "c8c9Open": direct_open}
        if reply in ("Hb7", "Hc7"):
            assert not c8_legal
            row["checkedObstruction"] = "H(b,2) defense cuts c7-c8"
        elif reply == "e3":
            distance = goal(b, 1, deleted(walls))
            assert distance == 3
            row["BGoalDistance"] = distance
            row["checkedObstruction"] = "deferred-repair clock precondition fails"
        elif reply == "Hb8":
            assert c8_legal and not direct_open
            row["checkedObstruction"] = "direct c8-c9 exit is cut"
        else:
            assert c8_legal
            after_c8 = legal_a["c8"]
            if "Hb8" in dict(actions(after_c8, identity)):
                after_hb8 = dict(actions(after_c8, identity))["Hb8"]
                next_a = dict(actions(after_hb8, identity))
                assert "Ha7" not in next_a
                row["Ha7RepairLegalAfterHb8"] = False
                if reply in ("Va7", "Va8"):
                    after_b8 = next_a["b8"]
                    assert "a8" not in dict(actions(after_b8, identity))
                    row["SuffixMoveA8LegalAfterB8"] = False
                    row["checkedObstruction"] = "H(a,7) repair and a8 suffix step fail"
                else:
                    assert "b8" not in next_a
                    row["SuffixMoveB8LegalAfterHb8"] = False
                    row["checkedObstruction"] = "H(a,7) repair and b8 entry fail"
            else:
                raise AssertionError(f"Hb8 must be legal after c8 in {reply}")
        rows.append(row)
    print(json.dumps({"entry": ["c7", "d3", "A"], "stocksBeforeAttack": [9, 7],
                      "attack": "Hb2", "legalBReplies": len(replies),
                      "exceptions": rows,
                      "claim": "These checks refute only the prescribed c8/repair policy."},
                     indent=2))


if __name__ == "__main__":
    assert not sys.flags.optimize
    main()

