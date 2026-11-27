"""Probe A moves before the guarded route, with exact enumeration of B replies."""
from pathlib import Path
from runpy import run_path
import argparse
from collections import Counter
import json
import sys

HERE = Path(__file__).resolve().parent
R = run_path(str(HERE / "frontier-vb7-c6-guarded-routes.py"))
LEGAL, CELL, WALL = (R[k] for k in ("LEGAL", "CELL", "WALL"))
NAME, COMPATIBLE = (R[k] for k in ("NAME", "COMPATIBLE"))
ROOF = frozenset(("Va7", "Va8", "Vc5", "Hb5", "Va6", "Vb5", "Ha6", "Hc6", "Ha4",
                  "Va4", "Ha7", "Hb6", "Hb7", "Vb4", "Vb6", "Hc4", "Vd5"))


def replay(history):
    state = CELL("e1"), CELL("e9"), 0, (10, 10), ()
    for action in history:
        state = LEGAL(state)[action]
    return state


def finish_witness(state):
    witness = R["one_guard_route"](state)
    if witness is None:
        return None
    walls, after, path = witness
    guard = walls[0][0] + NAME(walls[0][1:]) if walls else None
    return {"guard": guard, "route": list(map(NAME, path))}


def verify_finish(state, witness):
    guard = witness["guard"]
    if guard is not None:
        state = LEGAL(state)[guard]
    R["verify_route"](state, tuple(map(CELL, witness["route"])))


def main():
    if sys.flags.optimize:
        raise RuntimeError("Run without Python optimization")
    parser = argparse.ArgumentParser()
    parser.add_argument("--arrival", nargs=2, default=["g4", "f4"])
    parser.add_argument("--replies", nargs="+", default=["e4", "Hc5", "Vb5", "Va6", "Ha7"])
    parser.add_argument("--output", type=Path, default=HERE / "frontier-vb7-c6-preparation-pilot.json")
    args = parser.parse_args()
    data = json.loads((HERE / "frontier-vb7-c8-funnel.json").read_text("utf-8-sig"))
    history = data["history"] + [args.arrival[0], "c7", args.arrival[1], "c6"]
    c6 = replay(history)
    scripts = {}
    for move, state in LEGAL(c6).items():
        if move not in args.replies:
            continue
        candidates = {}
        for preparation, child in LEGAL(state).items():
            if len(preparation) != 2 and preparation not in ROOF:
                continue
            proof = {}
            gaps = []
            for reply, after in LEGAL(child).items():
                if after == "B-wins":
                    gaps.append(reply)
                    continue
                witness = finish_witness(after)
                if witness is None:
                    gaps.append(reply)
                else:
                    proof[reply] = witness
            for reply, after in LEGAL(child).items():
                if reply in proof:
                    verify_finish(after, proof[reply])
            candidates[preparation] = {"verified": len(proof), "gaps": gaps, "finish": proof}
        scripts[move] = candidates
        if candidates:
            best = min(candidates, key=lambda move: len(candidates[move]["gaps"]))
            print(move, best, candidates[best]["verified"], len(candidates[best]["gaps"]), flush=True)
    args.output.write_text(json.dumps({"history": history, "scripts": scripts}, indent=2) + "\n",
                           encoding="utf-8")
    print("Initial reply count:", len(scripts))
    print("Verified conditional policies:", sum(not candidate["gaps"]
          for candidates in scripts.values() for candidate in candidates.values()))


if __name__ == "__main__":
    main()
