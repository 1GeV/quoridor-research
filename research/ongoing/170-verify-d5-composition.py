"""Compose the verified continuations over the exact d5/f4 legal menu."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
STAGE = run_path(str(HERE / "168-verify-d5-exact-residual.py"))
ACTIONS, CELL, REPLAY, load = (STAGE[key] for key in ("ACTIONS", "CELL", "REPLAY", "load"))
OUT = HERE / "170-d5-composition-check.json"
PAIR_FILES = (
    "163-d5-hidden-pair-transfer-check.json",
    "164-d5-reference-wall-transfer-check.json",
    "165-d5-c6-wall-transfer-check.json",
    "166-d5-more-reference-walls-check.json",
    "167-d5-four-major-references-check.json",
    "168-d5-exact-residual-check.json",
    "169-d5-adaptive-residual-check.json",
)


def compose():
    seam = load("100-d5-seam-transfer-check.json")
    cut_history = seam["history_before_A_repair"]
    assert cut_history[-1] == "Vc4" and seam["repair"] == "Vd3"
    history = cut_history[:-1]
    root = REPLAY(history)
    assert len(history) == 41 and root[:4] == (CELL("d5"), CELL("f4"), 1, (4, 5))
    first_actions = ACTIONS(root)
    assert first_actions["Vc4"] == REPLAY(cut_history)
    pawn = load("159-d5-pawn-menu-complete-check.json")
    east = load("98-c5-complete-check.json")
    pawn_histories = {**pawn["histories"], "e4": east["history"]}
    assert len(pawn_histories) == 4
    assert pawn["overall_deadline"] == len(east["history"]) + east["bound_from_B_turn"] == 61
    assert set(pawn_histories) == {name for name in first_actions if name[0] not in "HV"}
    for move, line in pawn_histories.items():
        assert line == history + [move, "c5"]
        assert REPLAY(line) == ACTIONS(first_actions[move])["c5"]

    wall_pawn = load("160-d5-wall-pawn-transposition-check.json")
    wall_seam = load("161-d5-delayed-seam-check.json")
    early_va7 = load("162-d5-va7-first-win-check.json")
    assert wall_pawn["history"] == wall_seam["prefix"] == history
    assert early_va7["history"] == history + ["Va7"]
    second_va7 = ACTIONS(ACTIONS(first_actions["Va7"])["c5"])
    assert second_va7.keys() == early_va7["deadlines"].keys()

    cases = {}
    counts = Counter()
    for file in PAIR_FILES:
        data = load(file)
        assert data["prefix"] == history
        stage = int(file.split("-")[0])
        if stage == 163:
            additions = {label: data["deadline_for_covered_pairs"] for label in data["verified_pairs"]}
        else:
            records = data["proofs"] if stage >= 168 else data["new_pairs"]
            additions = {label: record["deadline"] for label, record in records.items()}
        assert cases.keys().isdisjoint(additions)
        cases.update({key: (stage, deadline) for key, deadline in additions.items()})
        if stage != 163:
            assert len(cases) == data["total_covered_pairs"]
        counts[stage] = len(additions)
    assert len(cases) == 3890

    virtual = {move: ACTIONS(REPLAY(line)) for move, line in pawn_histories.items()}
    replies = {move: {"stage": 98 if move == "e4" else 159, "deadline": 61}
               for move in pawn_histories}
    replies["Vc4"] = {"stage": 156, "deadline": 91}
    pair_states = {}
    checks = Counter()
    for first, first_state in first_actions.items():
        if first in replies:
            continue
        assert first[0] in "HV"
        at_c5 = ACTIONS(first_state)["c5"]
        assert at_c5[:4] == (CELL("c5"), CELL("f4"), 1, (4, 4))
        second_replies = {}
        for reply, state in ACTIONS(at_c5).items():
            assert isinstance(state, tuple)
            if reply[0] not in "HV":
                assert wall_pawn["pawn_reply_histories"][first][reply] == history + [first, "c5", reply]
                assert state == virtual[reply][first]
                check = (160, 61)
                checks["wall_then_pawn"] += 1
            elif reply == "Vc4":
                check = (161, wall_seam["cases"][first])
                checks["delayed_seam"] += 1
            else:
                label = "/".join(sorted((first, reply)))
                assert state[:4] == (CELL("c5"), CELL("f4"), 0, (4, 3))
                assert pair_states.setdefault(label, state) == state
                check = cases[label]
                checks["ordinary_wall_pairs"] += 1
            second_replies[reply] = check
        if first == "Va7":
            assert early_va7["deadline"] == max(early_va7["deadlines"].values())
            assert max(bound for _, bound in second_replies.values()) <= early_va7["deadline"]
        replies[first] = {"action": "c5", "second_replies": second_replies,
                          "deadline": max(bound for _, bound in second_replies.values())}
    assert pair_states.keys() == cases.keys()
    assert replies.keys() == first_actions.keys() and len(replies) == 95
    assert checks == {"wall_then_pawn": 352, "delayed_seam": 85, "ordinary_wall_pairs": 7780}
    result = {"history": history, "position": ["d5", "f4"], "stocks": [4, 5], "turn": "B",
              "first_replies": replies, "pairs_by_stage": dict(counts), "checks": dict(checks),
              "latest_finish": max(record["deadline"] for record in replies.values())}
    assert result["latest_finish"] == 91
    return json.loads(json.dumps(result))


def main():
    assert sys.flags.optimize == 0
    result = compose()
    if sys.argv[1:] == ["--record"]:
        OUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert not sys.argv[1:] and load(OUT.name) == result
    print("All", len(result["first_replies"]), "legal first replies at d5/f4 verified.")
    print("Deadline", result["latest_finish"], "history checks", result["checks"])
    print("Pairs by stage", result["pairs_by_stage"])


if __name__ == "__main__":
    main()
