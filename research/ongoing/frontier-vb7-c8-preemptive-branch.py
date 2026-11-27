"""Try preempting hard second walls before descending from c8."""
import argparse
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
ADAPT = run_path(str(HERE / "frontier-vb7-c7-two-wall-near-closure.py"))
G = ADAPT["GUARDS"]
LEGAL, REPLAY = ADAPT["LEGAL"], ADAPT["REPLAY"]
PREEMPT = {"Hc4": ("Hb5", "Vb4"), "Hc5": ("Vb4", "Vc4"), "Vb5": ("Vc5", "Vd5"),
           "Vc3": ("Ha5", "Vb4"), "Vc4": ("Ha5", "Vb4"), "Va6": ("Vb4", "Vc5"),
           "Va8": ("Vb4", "Vc5")}


def read(name):
    return json.loads((HERE / name).read_text("utf-8"))


def certify_after_reply(state, leaf_only=False):
    if isinstance(state, str):
        return None
    immediate = ADAPT["direct_or_projected"](state)
    if immediate is not None or leaf_only:
        return immediate
    options = LEGAL(state)
    if "c7" not in options:
        return None
    children = LEGAL(options["c7"])
    preference = {name: i for i, name in enumerate(ADAPT["HARD_REPLIES"])}
    rows = {}
    for reply in sorted(children, key=lambda move: preference.get(move, len(preference))):
        child = children[reply]
        witness = ADAPT["direct_or_projected"](child)
        if witness is None:
            if isinstance(child, str):
                return None
            witness = ADAPT["build"](child, ("c6",))
        if witness is None:
            return None
        rows[reply] = witness
    return {"action": "c7", "replies": rows}


def main():
    assert not sys.flags.optimize
    parser = argparse.ArgumentParser()
    parser.add_argument("first_wall", choices=sorted(PREEMPT))
    parser.add_argument("prepare")
    parser.add_argument("--replay", action="store_true")
    parser.add_argument("--leaf-only", action="store_true")
    args = parser.parse_args()
    assert args.prepare in PREEMPT[args.first_wall]
    history = [*read("frontier-vb7-c8-funnel.json")["history"], args.first_wall]
    root = REPLAY(history)
    assert args.prepare in LEGAL(root)
    next_replies = LEGAL(LEGAL(root)[args.prepare])
    suffix = "-leaf" if args.leaf_only else ""
    name = f"frontier-vb7-c8-preemptive-{args.first_wall}-{args.prepare}{suffix}-check.json"
    if args.replay:
        recorded = read(name)
        assert recorded["history"] == history and recorded["preparation"] == args.prepare
        verified = {reply: list(G["verify"](next_replies[reply], proof["proof"]))
                    for reply, proof in recorded["verified"].items()}
        assert all(verified[reply] == item["verified"] for reply, item in recorded["verified"].items())
        assert set(next_replies) == set(verified) | set(recorded["uncovered"])
        assert set(verified).isdisjoint(recorded["uncovered"])
        if not recorded["uncovered"]:
            assert list(G["verify"](root, {"action": args.prepare,
                                          "replies": {key: value["proof"] for key, value in recorded["verified"].items()}})) == recorded["win"]
        print(json.dumps({"replayed": len(verified), "uncovered": recorded["uncovered"]}))
        return
    verified, misses = {}, []
    for reply, state in next_replies.items():
        proof = certify_after_reply(state, args.leaf_only)
        if proof:
            verified[reply] = {"proof": proof, "verified": list(G["verify"](state, proof))}
        else:
            misses.append(reply)
        if (len(verified) + len(misses)) % 10 == 0:
            print(json.dumps({"covered_so_far": len(verified), "uncovered": misses}), flush=True)
    output = {"history": history, "preparation": args.prepare,
              "verified": verified, "uncovered": misses, "all_replies": len(next_replies)}
    if not misses:
        output["win"] = list(G["verify"](root, {"action": args.prepare,
                                                "replies": {key: value["proof"] for key, value in verified.items()}}))
    target = HERE / name
    tmp = target.with_suffix(".tmp")
    tmp.write_text(json.dumps(output) + "\n", "utf-8")
    tmp.replace(target)
    print(json.dumps({"covered": len(verified), "uncovered": misses, "win": output.get("win")}))


if __name__ == "__main__":
    main()
