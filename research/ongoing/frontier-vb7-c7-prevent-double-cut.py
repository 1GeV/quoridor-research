"""Try a preventive wall at c7 before the V(b,5) double cuts."""
from pathlib import Path
from runpy import run_path
import argparse
import json
import sys

HERE = Path(__file__).resolve().parent
TOOLS = run_path(str(HERE / "frontier-vb7-c6-contact-policy.py"))
LEGAL, REPLAY = TOOLS["LEGAL"], TOOLS["REPLAY"]
C = TOOLS["CONTACT"]
ACTIONS = ("Vb4", "Hb5", "Vb6", "Ha5", "Va7", "Hb6", "Vc4", "Vc5", "Hc6", "Vd5")
OTHER_CUTS = {
    "Va6": ("Vc3", "Vc4", "Hc3", "Hc4", "Vc5"),
    "Vc3": ("Va7", "Va5", "Ha6", "Vc5"),
    "Vc4": ("Va7", "Va5", "Ha6", "Vc5"),
    "Vb5": ("Vc5", "Vc4", "Vd3", "Vd5", "Hc4", "Hc5"),
}


def discover(position, action):
    deferred = []
    offspring = LEGAL(LEGAL(position)[action])
    proof = {}
    for reply, after in offspring.items():
        if after == "B-wins":
            deferred.append(reply)
            continue
        witness = TOOLS["leaf"](after) or C["find_leaf"](after, both_routes=True)
        if witness is None and "c6" in LEGAL(after):
            witness = TOOLS["pure_tail"](after, "c6")
        if witness is None:
            deferred.append(reply)
        else:
            proof[reply] = witness
    if not deferred:
        return len(offspring), deferred, {"action": action, "replies": proof}
    return len(offspring), deferred, None


def main():
    assert not sys.flags.optimize
    parser = argparse.ArgumentParser()
    parser.add_argument("--replay", action="store_true")
    parser.add_argument("--remaining", action="store_true")
    args = parser.parse_args()
    suffix = "-remaining" if args.remaining else ""
    output = HERE / f"frontier-vb7-c7-prevent-double-cut{suffix}-check.json"
    if args.replay:
        for row in json.loads(output.read_text("utf-8")):
            if row.get("proof"):
                board = REPLAY(row["history"])
                assert list(TOOLS["verify"](board, row["proof"])) == row["verified"]
        return
    funnel = json.loads((HERE / "frontier-vb7-c8-funnel.json").read_text("utf-8"))
    results = []
    cuts = OTHER_CUTS if args.remaining else ("Hc4", "Hc5")
    for cut in cuts:
        history = [*funnel["history"], "g4", "c7", cut]
        position = REPLAY(history)
        assert position[:4] == ((3, 7), (7, 4), 0, (4, 4))
        available = LEGAL(position)
        for action in dict.fromkeys((*OTHER_CUTS.get(cut, ()), *ACTIONS)):
            if action not in available:
                continue
            total, deferred, proof = discover(position, action)
            entry = {"history": history, "cut": cut, "action": action, "legal_replies": total,
                     "deferred": deferred}
            if proof:
                entry.update({"proof": proof, "verified": list(TOOLS["verify"](position, proof))})
            results.append(entry)
            tmp = output.with_suffix(".tmp")
            tmp.write_text(json.dumps(results) + "\n", encoding="utf-8")
            tmp.replace(output)
            print(json.dumps({key: value for key, value in entry.items() if key not in ("history", "proof")}), flush=True)
            if proof:
                break


if __name__ == "__main__":
    main()
