"""Transfer c7 continuations across the two orders of a pawn move and a wall."""
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
RULES = run_path(str(HERE / "frontier-vb7-c6-pawn-neighbors.py"))
LEGAL, REPLAY = RULES["LEGAL"], RULES["REPLAY"]


def read(name):
    return json.loads((HERE / name).read_text("utf-8"))


def main():
    assert not sys.flags.optimize
    base = read("frontier-vb7-c8-funnel.json")["history"]
    before = REPLAY(base)
    parent = read("frontier-vb7-c7-g4-parent-check.json")
    assert parent["parent"] == [*base, "g4", "c7"]
    example = HERE / "frontier-vb7-c7-early-vb5-complete-check.json"
    early_proof = read(example.name) if example.exists() else None
    checked, pending, unavailable = {}, [], [],
    reply_g4 = LEGAL(REPLAY(parent["parent"]))
    for first, state in LEGAL(before).items():
        if len(first) != 3:
            continue
        after_c7 = LEGAL(state)["c7"]
        answers = LEGAL(after_c7)
        if "g4" not in answers:
            unavailable.append(first)
            continue
        assert first in reply_g4 and answers["g4"] == reply_g4[first]
        if first in parent["proof_by_reply"]:
            checked[first] = parent["proof_by_reply"][first]
        elif first == "Vb5" and early_proof:
            assert early_proof["history"] == [*parent["parent"], first]
            assert early_proof["winner"] == "A"
            checked[first] = {"action": early_proof["action"],
                              "bound_after_reply": early_proof["half_turn_bound_from_A_turn"]}
        else:
            pending.append(first)
    assert len(checked) + len(pending) + len(unavailable) == len(LEGAL(before)) - 4
    report = {"history": base, "transposed_wall_pawn_pairs": len(checked),
              "pending_proof": pending, "g4_illegal_after": unavailable, "continuations": checked}
    (HERE / "frontier-vb7-c7-wall-pawn-transpositions-check.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in report.items() if key not in ("history", "continuations")}))


if __name__ == "__main__":
    main()
