"""Close small wall-pair gaps with explicit early guarded-route preparations."""
from pathlib import Path
from runpy import run_path
import argparse
import json
import sys

HERE = Path(__file__).resolve().parent
REPAIRS = run_path(str(HERE / "frontier-vb7-c6-neighbor-repairs.py"))
GUARDS = REPAIRS["GUARDS"]
LEGAL, REPLAY = REPAIRS["LEGAL"], REPAIRS["REPLAY"]
read = REPAIRS["read"]
PROBE = ("Hb5", "Vb4", "Vc5", "c6", "Vc4", "Ha5", "b7", "c8", "Va7", "Hb6",
         "Va6", "Ha4", "Hc4", "Vd5", "Vb6", "Hb7")
HARD_REPLIES = ("Vb5", "Va8", "Hc4", "Hc5", "Va6", "Vb4", "Va7", "Hc6")


def direct_or_projected(child):
    if isinstance(child, str):
        return None
    return GUARDS["leaf"](child) or GUARDS["CONTACT"]["find_leaf"](child, both_routes=True)


def build(state, priorities=()):
    # Try an early guard before the obvious reply restricts the exit.
    available = LEGAL(state)
    for action in dict.fromkeys((*priorities, *PROBE)):
        if action not in available:
            continue
        after = available[action]
        if after == "A-wins":
            return {"action": action}
        replies = LEGAL(after)
        if "B-wins" in replies:
            continue
        by_reply = {}
        preference = {name: i for i, name in enumerate(HARD_REPLIES)}
        for reply in sorted(replies, key=lambda name: preference.get(name, len(preference))):
            proof = direct_or_projected(replies[reply])
            if not proof:
                break
            by_reply[reply] = proof
        if by_reply.keys() == replies.keys():
            return {"action": action, "replies": by_reply}
    return None


def main():
    assert not sys.flags.optimize
    parser = argparse.ArgumentParser()
    parser.add_argument("--replay", action="store_true")
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--first-wall")
    selection.add_argument("--first-pawn", choices=("h3", "h5", "i4"))
    parser.add_argument("--start", type=int, default=0)
    parser.add_argument("--count", type=int, default=24)
    args = parser.parse_args()
    census = read("frontier-vb7-c7-pair-census.json")
    base = read("frontier-vb7-c8-funnel.json")["history"]
    assert census["history"] == base
    # Close the gaps from the first complete two-wall screening.
    pairs = {(p, q) for p, entry in census["by_first"].items()
             if len(p) == 3 and 0 < len(entry["unresolved"]) <= 2
             for q in entry["unresolved"] if len(q) == 3}
    first = args.first_wall or args.first_pawn
    if first:
        assert first in census["by_first"]
        assert args.start >= 0 and args.count > 0
        kind, group_count = ("two-wall", 3711) if args.first_wall else ("mixed", 352)
        # The initial route screen fixes the batch even after new wins enter the census.
        baseline = read(f"frontier-vb7-c7-{kind}-0-{group_count}-projected-check.json")
        candidates = sorted(tuple(pair) for bucket in baseline["uncovered"]
                            for pair in bucket if pair[0] == first)
        through = min(args.start + args.count, len(candidates))
        assert args.start < through
        selected = candidates[args.start:through]
        pairs = set(selected)
        name = f"frontier-vb7-c7-{kind}-adaptive-{first}-{args.start}-{through}-check.json"
    else:
        name = "frontier-vb7-c7-two-wall-near-closure-check.json"
    dest = HERE / name
    if args.replay:
        saved = read(name)
        assert saved["history"] == base and saved.get("complete", True)
        if first:
            replayed = {tuple(pair) for row in saved["verified"] for pair in row["paired_placements"]}
            deferred = {tuple(pair) for row in saved["uncovered"] for pair in row}
            assert replayed.isdisjoint(deferred)
            assert {pair for pair in replayed | deferred if pair[0] == first} == pairs
        for row in saved["verified"]:
            positions = [REPLAY([*base, p, "c7", q]) for p, q in row["paired_placements"]]
            assert all(pos == positions[0] for pos in positions)
            assert list(GUARDS["verify"](positions[0], row["proof"])) == row["verification"]
        print(json.dumps({"checked_groups": len(saved["verified"])}))
        return
    initial = LEGAL(REPLAY(base))
    second_replies = {reply: LEGAL(LEGAL(node)["c7"]) for reply, node in initial.items()}
    grouped = {}
    for p, q in sorted(pairs):
        assert p != q
        left = second_replies[p][q]
        reverse = second_replies.get(q, {}).get(p)
        if reverse is None:
            assert args.first_pawn
            grouped[left] = [[p, q]]
        else:
            assert left == reverse
            grouped[left] = sorted([[p, q], [q, p]])
    checked, open_pairs = [], []
    for state, pair in grouped.items():
        proof = build(state)
        if proof:
            row = {"paired_placements": pair, "proof": proof,
                   "verification": list(GUARDS["verify"](state, proof))}
            checked.append(row)
        else:
            open_pairs.append(pair)
        print(json.dumps({"paired_placements": pair, "verified": bool(proof)}), flush=True)
        payload = {"history": base, "verified": checked, "uncovered": open_pairs,
                   "complete": len(checked) + len(open_pairs) == len(grouped)}
        temp = dest.with_suffix(".tmp")
        temp.write_text(json.dumps(payload) + "\n", encoding="utf-8")
        temp.replace(dest)


if __name__ == "__main__":
    main()
