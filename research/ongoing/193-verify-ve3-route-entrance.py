"""Verify route entrances and one-turn-delayed Vd4 transpositions."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
LIVE = run_path(str(HERE / "191-verify-d6-one-wall-ranked-policies.py"))
DIRECT = LIVE["DIRECT"]
ACTIONS, CELL, NAME, REPLAY, GRAPH, RULES, load = (
    DIRECT[key] for key in ("ACTIONS", "CELL", "NAME", "REPLAY", "GRAPH", "RULES", "load")
)
OUT = HERE / "193-ve3-route-entrance-check.json"
SUFFIX = "e4 e3 d3 c3 b3 b4 b5"
ENTRANCES = ("d5 e5 ", "d5 d4 ", "d5 d6 e6 e5 ")


def inspect(state, path, start_half_turn=44, first_reply_excluded=()):
    a, b, turn, stocks, board = state
    assert a == path[0] and turn == 0 and stocks[1] > 0
    closed = RULES["closed"](board)
    opponents = {b}
    for step, (here, dest) in enumerate(zip(path, path[1:])):
        if GRAPH["EDGE"](here, dest) in closed:
            return {"reason": "closed edge", "step": step, "edge": [NAME(here), NAME(dest)]}
        if step:
            edges = GRAPH["path_edges"](path[step:])
            cuts = []
            for label, trial in GRAPH["cut_trials"](board, edges):
                if step == 1 and label in first_reply_excluded:
                    continue
                if here in RULES["goal_component"](trial, 9):
                    affected = opponents & RULES["goal_component"](trial, 1)
                    if affected:
                        cuts.append(label)
            if cuts:
                return {"reason": "cut test", "step": step, "walls": sorted(cuts)}
            opponents = GRAPH["project"](opponents, here, closed)
        if here in opponents or dest in opponents or any(b[1] == 1 for b in opponents):
            return {"reason": "pawn envelope", "step": step, "to": NAME(dest)}
    return {"arrival": "b5", "half_turn": start_half_turn - 1 + 2 * (len(path) - 1),
            "defenders": sorted(map(NAME, opponents)), "remaining_B_upper_bound": stocks[1]}


def covered():
    history = load("192-d6-d5-east-composition-check.json")["history"]
    predecessor = REPLAY(history[:-1])
    assert len(history) == 44 and history[-3:] == ["Hc3", "Ve3", "Vd4"]
    assert predecessor[:4] == (CELL("d5"), CELL("g4"), 1, (3, 3))
    replies = ACTIONS(predecessor)
    known = replies["Vd4"]
    assert known == REPLAY(history)
    after_d6 = ACTIONS(ACTIONS(known)["d6"])
    routes, transpositions = {}, {}
    count = Counter()
    for reply, state in sorted(replies.items()):
        if reply == "Vd4":
            continue
        assert isinstance(state, tuple) and state[0] == CELL("d5")
        tests = {entrance.strip(): inspect(state, GRAPH["path_cells"](entrance + SUFFIX))
                 for entrance in ENTRANCES}
        routes[reply] = tests
        if any("arrival" in test for test in tests.values()):
            count["protected_entrance"] += 1
        if reply[0] not in "HV":
            count["pawn"] += 1
        else:
            count["wall"] += 1
        d6 = ACTIONS(state).get("d6")
        if d6 is None:
            continue
        delayed = ACTIONS(d6).get("Vd4")
        if delayed is not None:
            assert after_d6[reply] == delayed
            transpositions[reply] = history[:-1] + [reply, "d6", "Vd4"]
    assert len(routes) == 79
    exact = {}
    for reply in ("g3", "f4", "h4", "g5"):
        state = replies[reply]
        e5 = ACTIONS(state)["e5"]
        he4 = ACTIONS(e5)["He4"]
        assert "e4" not in ACTIONS(he4)
        d4 = ACTIONS(state)["d4"]
        vd4 = ACTIONS(d4)["Vd4"]
        assert "e4" not in ACTIONS(vd4)
        exact[reply] = {"via_e5": history[:-1] + [reply, "e5", "He4"],
                        "via_d4": history[:-1] + [reply, "d4", "Vd4"]}
    return {"history": history[:-1], "replies": len(replies), "counts": dict(count),
            "test_results": routes, "delayed_Vd4_transpositions": transpositions,
            "exact_immediate_blocks_of_two_approaches": exact}


def main():
    assert sys.flags.optimize == 0
    result = covered()
    if sys.argv[1:] == ["--record"]:
        OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    else:
        assert not sys.argv[1:] and load(OUT.name) == result
    print("Ve3 alternatives", result["counts"], "delayed Vd4 transpositions",
          len(result["delayed_Vd4_transpositions"]))
    for route in (s.strip() for s in ENTRANCES):
        counts = Counter(test[route].get("reason", "protected") for test in result["test_results"].values())
        print(route, dict(counts))
    print("Exact cuts tested after each of the four pawn replies")


if __name__ == "__main__":
    main()
