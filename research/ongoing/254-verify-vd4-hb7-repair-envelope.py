"""Enumerate and verify the V(b,6)–H(b,7) arrival family."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
POCKET = run_path(str(HERE / "253-verify-vd4-hb7-strip-obstruction.py"))
ACTIONS, CELL, REPLAY, RULES, NAME, load, TOOL = (
    POCKET[key] for key in ("ACTIONS", "CELL", "REPLAY", "RULES", "NAME", "load", "TOOL")
)
CHECK = TOOL["PREVIOUS"]["check"]
OUT = HERE / "254-vd4-hb7-repair-envelope-check.json"
MAIN = "c7 c6 c5 b5 b6 b7 a7 a8 a9"
EAST = "c7 c6 c5 b5 b6 b7 a7 a8 b8 c8 c9"
LEAVES = (
    {"finish": [None, MAIN]},
    {"finish": ["Vb8", MAIN]},
    {"finish": [None, EAST]},
    {"finish": ["Va8", EAST]},
)


def pawn_moves(state):
    a, b, side, stock, board = state
    origin, other = (b, a) if side else (a, b)
    for move in RULES["movable"](origin, other, RULES["closed"](board)):
        assert move[1] != (1 if side else 9)
        child = (a, move) if side else (move, b)
        yield NAME(move), (*child, 1 - side, stock, board)


def fixtures(prefix, cut="Hb7"):
    root = REPLAY(prefix)
    assert root[:4] == (CELL("d5"), CELL("g4"), 1, (3, 3))
    arrivals = {root: []}
    for destination in ("d4", "d3", "c3", "c4", "c5", "c6", None):
        following = {}
        for node, suffix in arrivals.items():
            replies = dict(pawn_moves(node))
            if node[3][1] == 3:
                extra = ACTIONS(node).get("Vb6")
                if extra is not None:
                    replies["Vb6"] = extra
            for reply, child in replies.items():
                child_history = suffix + [reply]
                if destination is None:
                    if child[3] == (3, 2):
                        following[child] = child_history
                    continue
                moves = dict(pawn_moves(child))
                assert destination in moves
                following[moves[destination]] = child_history + [destination]
        arrivals = following
    checked = {}
    for arrival, witness in arrivals.items():
        assert len(prefix + witness) == 56
        assert REPLAY(prefix + witness) == arrival
        after_c7 = dict(pawn_moves(arrival))["c7"]
        after_cut = ACTIONS(after_c7).get(cut)
        if after_cut is None:
            continue
        assert after_cut[:4] == (CELL("c7"), arrival[1], 0, (3, 1))
        cut_history = prefix + witness + ["c7", cut]
        assert REPLAY(cut_history) == after_cut
        checked[NAME(arrival[1])] = after_cut, cut_history
    return len(arrivals), checked


def discover(state, discovery):
    action = "Vb3"
    first = ACTIONS(state).get(action)
    if first is None:
        return None
    replies = {}
    for label, child in sorted(ACTIONS(first).items()):
        if not isinstance(child, tuple):
            return None
        for plan in LEAVES:
            try:
                CHECK(child, plan, Counter())
            except AssertionError:
                continue
            break
        else:
            plan = discovery.leaf(child, cap=12)
            if plan is None:
                return None
        replies[label] = plan
    return {"action": action, "replies": replies}


def verify(saved=None):
    previous = load("251-vd4-sixth-rank-entry-check.json")
    prefix = previous["history"] + ["Vd4", "Hd5"]
    total, states = fixtures(prefix)
    covered = {}
    if saved is None:
        discovery = TOOL["Adaptive"](8, 80000, 8000)
        names = ["g4"] + sorted(states.keys() - {"g4"})
    else:
        names = sorted(saved["covered"])
    for name in names:
        state, history = states[name]
        if saved is None:
            try:
                plan = discover(state, discovery)
            except TOOL["BudgetReached"]:
                break
            if plan is None:
                continue
        else:
            plan = saved["covered"][name]["policy"]
        counts = Counter()
        bound = CHECK(state, plan, counts)
        covered[name] = {"history": history, "policy": plan, "A_win_by": 58 + bound,
                         "checks": dict(counts)}
    assert "g4" in covered
    return {"prefix": prefix, "arrivals_after_56": total, "legal_cut_B_squares": sorted(states),
            "covered": covered, "open": sorted(states.keys() - covered.keys())}


def main():
    assert not sys.flags.optimize
    record = sys.argv[1:] == ["--record"]
    assert record or not sys.argv[1:]
    saved = None if record else load(OUT.name)
    report = verify(saved)
    if record:
        OUT.write_text(json.dumps(report, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert saved == report
    print("Verified", len(report["covered"]), "of", len(report["legal_cut_B_squares"]),
          "H(b,7) cut positions. Open", report["open"])
    print({name: row["A_win_by"] for name, row in report["covered"].items()})


if __name__ == "__main__":
    main()
