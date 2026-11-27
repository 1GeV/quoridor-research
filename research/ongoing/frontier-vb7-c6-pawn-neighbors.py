"""Test the existing guarded-route method on nearby exact c6 arrivals."""
import argparse
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
GUARDS = run_path(str(HERE / "frontier-vb7-c6-contact-policy.py"))
MENU = GUARDS["BASE"]["CANDIDATES"]
LEGAL = GUARDS["LEGAL"]
REPLAY = GUARDS["REPLAY"]


def build(history):
    frontier = LEGAL(REPLAY(history))
    proof = {}
    for action, after in frontier.items():
        if after == "B-wins":
            continue
        tail = GUARDS["leaf"](after)
        if tail is None:
            for preparation in MENU:
                if preparation not in LEGAL(after):
                    continue
                tail = GUARDS["pure_tail"](after, preparation)
                if tail:
                    break
        if tail:
            proof[action] = tail
    return {"history": history, "proof": proof}


def verify(result):
    state = REPLAY(result["history"])
    frontier = LEGAL(state)
    checked = {
        action: GUARDS["verify"](frontier[action], proof)
        for action, proof in result["proof"].items()
    }
    return {
        "approach": result["history"][-4::2],
        "opponent": GUARDS["CONTACT"]["G"]["NAME"](state[1]),
        "known": len(checked),
        "total": len(frontier),
        "uncovered": sorted(set(frontier) - set(checked)),
        "half_turn_bound": 1 + max((rank for rank, _ in checked.values()), default=0),
        "leaf_count": sum(count for _, count in checked.values()),
    }


def main():
    assert not sys.flags.optimize
    parser = argparse.ArgumentParser()
    parser.add_argument("--replay", action="store_true")
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--walls", nargs=2, type=int, metavar=("START", "COUNT"))
    selection.add_argument("--other-pawns", action="store_true")
    parser.add_argument("--via", choices=("g4", "h3", "h5", "i4"), default="g4")
    args = parser.parse_args()
    assert args.walls is not None or args.via == "g4"
    if args.other_pawns:
        output = HERE / "frontier-vb7-c6-other-pawn-neighbors.json"
    elif args.walls is None:
        output = HERE / "frontier-vb7-c6-pawn-neighbors.json"
    else:
        output = HERE / f"frontier-vb7-c6-{args.via}-wall-neighbors-{args.walls[0]}-{args.walls[1]}.json"
    if args.replay:
        data = json.loads(output.read_text("utf-8"))
        for item in data:
            assert item["summary"] == verify(item)
            print(json.dumps(item["summary"]), flush=True)
        return
    funnel = json.loads((HERE / "frontier-vb7-c8-funnel.json").read_text("utf-8"))
    base = funnel["history"]
    cases = []
    approaches = (("g4", "g3"), ("g4", "h4"), ("g4", "g5"))
    if args.other_pawns:
        first_moves = [move for move in LEGAL(REPLAY(base)) if len(move) == 2 and move != "g4"]
        assert set(first_moves) == {"h3", "h5", "i4"}
        approaches = [(first, second) for first in first_moves
                      for second in LEGAL(REPLAY([*base, first, "c7"])) if len(second) == 2]
    elif args.walls is not None:
        first, count = args.walls
        assert first >= 0 and count > 0
        wall_options = [action for action in LEGAL(REPLAY([*base, args.via, "c7"])) if len(action) == 3]
        assert len(wall_options) == 88 and first + count <= len(wall_options)
        approaches = [(args.via, action) for action in wall_options[first:first + count]]
    for first, second in approaches:
        history = [*base, first, "c7", second, "c6"]
        case = build(history)
        case["summary"] = verify(case)
        cases.append(case)
        output.write_text(json.dumps(cases) + "\n", encoding="utf-8")
        print(json.dumps(case["summary"]), flush=True)


if __name__ == "__main__":
    main()
