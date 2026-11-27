"""Check the exceptional Vg3/Vg4 pawn continuations and repair the h5 sample."""
import argparse
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
NEIGHBORS = run_path(str(HERE / "frontier-vb7-c6-pawn-neighbors.py"))
GUARDS = NEIGHBORS["GUARDS"]
LEGAL, REPLAY = NEIGHBORS["LEGAL"], NEIGHBORS["REPLAY"]
C = GUARDS["CONTACT"]
PREP = ("Vc5", "Vc4", "Ha5", "Vb4", "Hb6", "Va7", "Hb5", "Va6",
        "b6", "c5", "c4", "b4", "Hb4", "Vd5", "Hc4", "Va8")


def read(name):
    return json.loads((HERE / name).read_text("utf-8"))


def solve_gap(state):
    if state == "B-wins":
        return None
    immediate = GUARDS["leaf"](state) or C["find_leaf"](state, both_routes=True)
    if immediate:
        return immediate
    options = LEGAL(state)
    for move in PREP:
        if move not in options:
            continue
        first = options[move]
        if first == "A-wins":
            return {"action": move}
        replies = LEGAL(first)
        if "B-wins" in replies:
            continue
        proof, gaps = {}, {}
        for reply, after in replies.items():
            witness = GUARDS["leaf"](after) or C["find_leaf"](after, both_routes=True)
            if witness:
                proof[reply] = witness
            else:
                gaps[reply] = after
                if len(gaps) > 4:
                    break
        if len(gaps) > 4:
            continue
        for reply, after in gaps.items():
            menu = LEGAL(after)
            witness = None
            for prep in PREP:
                if prep in menu:
                    witness = GUARDS["pure_tail"](after, prep)
                    if witness:
                        break
            if witness is None:
                break
            proof[reply] = witness
        if proof.keys() == replies.keys():
            return {"action": move, "replies": proof}
    return None


def repair(case):
    frontier = LEGAL(REPLAY(case["history"]))
    for reply in sorted(frontier.keys() - case["proof"].keys()):
        witness = solve_gap(frontier[reply])
        if witness is not None:
            case["proof"][reply] = witness
    return case


def run():
    assert not sys.flags.optimize
    parser = argparse.ArgumentParser()
    parser.add_argument("family", choices=("wall-first", "h5"))
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    name = f"frontier-vb7-c6-neighbor-repairs-{args.family}-check.json"
    output = HERE / name
    base = read("frontier-vb7-c8-funnel.json")["history"]
    if args.family == "wall-first":
        histories = []
        for wall in ("Vg3", "Vg4"):
            prefix = [*base, wall, "c7"]
            available = LEGAL(REPLAY(prefix))
            pawns = sorted(action for action in available if len(action) == 2)
            assert pawns == ["h3", "h5", "i4"] and "g4" not in available
            histories.extend([*prefix, pawn, "c6"] for pawn in pawns)
        work = (NEIGHBORS["build"](history) for history in histories)
    else:
        source = read("frontier-vb7-c6-h5-wall-neighbors-0-12.json")
        assert len(source) == 12 and all(case["history"][:-4] == base for case in source)
        histories = [case["history"] for case in source]
        work = iter(source)
    if args.replay:
        checked = read(name)
        assert [case["history"] for case in checked] == histories
        for case in checked:
            assert case["summary"] == NEIGHBORS["verify"](case)
        print(json.dumps({"cases": len(checked),
                          "complete": sum(not case["summary"]["uncovered"] for case in checked)}))
        return
    result = []
    for case in work:
        case = repair(case)
        case["summary"] = NEIGHBORS["verify"](case)
        result.append(case)
        temp = output.with_suffix(".tmp")
        temp.write_text(json.dumps(result) + "\n", encoding="utf-8")
        temp.replace(output)
        print(json.dumps(case["summary"]), flush=True)
    assert [case["history"] for case in result] == histories


if __name__ == "__main__":
    run()
