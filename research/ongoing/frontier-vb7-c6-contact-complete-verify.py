"""Compose the checked c4 family with the guarded routes at the reference c6 arrival."""
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
CONTACT = run_path(str(HERE / "frontier-vb7-c6-contact-policy.py"))
CHECK = run_path(str(HERE / "slice-verify-streamed-pawn.py"))


def main():
    assert not sys.flags.optimize
    seed = json.loads((HERE / "frontier-vb7-c6-contact-policy.json").read_text("utf-8"))
    history = seed["history"]
    position = CONTACT["REPLAY"](history)
    reply_map = CONTACT["LEGAL"](position)
    proofs = seed["proof"]
    assert position[:4] == ((3, 6), (6, 4), 1, (4, 5))
    assert set(reply_map) - set(proofs) == {"Vb5"} and len(reply_map) == 94
    prepared = CONTACT["LEGAL"](reply_map["Vb5"])["Vc5"]
    assert prepared == CONTACT["REPLAY"]([*history, "Vb5", "Vc5"])

    prefix = "slice-c4-family-certificate.json.proof"
    family = CHECK["verify"](HERE / (prefix + ".jsonl"), HERE / (prefix + "-summary.json"),
                             bit_components=True)
    assert family["family_entry_history"] == [*history, "Vb5", "Vc5"]
    assert family["starting_positions"] == 3306 and family["reply_pairs"] == 6603
    assert family["winner"] == "A" and family["certified_stock"] == [0, 4]
    short_wins = [CONTACT["verify"](reply_map[reply], proof) for reply, proof in proofs.items()]
    result = {
        "history": history,
        "root": ["c6", "f4", "B"],
        "stock": [4, 5],
        "winner": "A",
        "all_replies": len(reply_map),
        "short_route_replies": len(short_wins),
        "short_route_leaves": sum(leaves for _, leaves in short_wins),
        "c4_family": family,
        "half_turn_bound": max(1 + max(n for n, _ in short_wins), 6 + family["half_turn_bound"]),
    }
    output = json.dumps(result, indent=2) + "\n"
    (HERE / "frontier-vb7-c6-contact-complete-check.json").write_text(output, encoding="utf-8")
    print(output, end="")


if __name__ == "__main__":
    main()
