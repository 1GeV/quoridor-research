"""Build or replay the Stage 111 certificate for the early V(b,4) layout."""
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
PROBE = run_path(str(HERE / "111-probe-seam-vb4.py"))
R = PROBE["R"]
GRAPH, RULES, CELL, NAME = (PROBE[key] for key in ("G", "F", "CELL", "NAME"))
REPLIES, LEGAL_WALL = PROBE["replies"], PROBE["wall"]
OUT = HERE / "111-seam-vb4-win-check.json"


def cases():
    initial, defenders = PROBE["LAYOUTS"]["Vb4"]
    closed = RULES["closed"](initial)
    start, first = CELL("c5"), CELL("c6")
    assert first not in defenders and first in GRAPH["neighbors"](start, closed)
    for first_reply, layout, possible in REPLIES(first, initial, defenders):
        if first_reply == "Vb6":
            action = "Hc5"
            pivot = first
            layout = LEGAL_WALL(first, layout, possible, action)
            assert layout is not None
        else:
            action = "c7" if first_reply == "Ha7" else "b6"
            pivot = CELL(action)
            assert pivot not in possible and pivot in GRAPH["neighbors"](first, RULES["closed"](layout))
        replies = {label: (trial, projected) for label, trial, projected in REPLIES(pivot, layout, possible)}
        yield first_reply, action, pivot, replies


def build():
    policy = {}
    for first_reply, action, pivot, replies in cases():
        plans = {}
        for label, (layout, defenders) in replies.items():
            plan = PROBE["finish"](pivot, layout, frozenset(defenders))
            assert plan is not None, (first_reply, label)
            plans[label] = plan
        policy[first_reply] = {"A_second": action, "B_second_observations": plans}
    return policy


def replay(policy):
    verified = set()
    count = 0
    bound = 0
    for first_reply, action, pivot, replies in cases():
        entry = policy[first_reply]
        plans = entry["B_second_observations"]
        assert entry["A_second"] == action and replies.keys() == plans.keys()
        for label, (layout, defenders) in replies.items():
            wall, route = plans[label]
            path = GRAPH["path_cells"](route)
            assert path[0] == pivot
            if wall:
                layout = LEGAL_WALL(pivot, layout, defenders, wall)
                assert layout is not None
                GRAPH["check_cuts"](layout, GRAPH["path_edges"](path), pivot, defenders)
                defenders = GRAPH["project"](defenders, pivot, RULES["closed"](layout))
            GRAPH["verify_finish"](layout, path, defenders, b_has_walls=True)
            bound = max(bound, 4 + 2 * len(path) - 3 + 2 * bool(wall))
        count += len(replies)
        verified.add(first_reply)
    assert verified == policy.keys()
    return {"B_first_observations": len(verified), "B_second_observations": count,
            "bound_from_turn_54": bound, "latest_winning_half_turn": 54 + bound}


def main():
    assert not sys.flags.optimize
    prefix = PROBE["PREFIX"]
    if sys.argv[1:] == ["--generate"]:
        policy = build()
        example = prefix + ["Vb4", "d4", "e4", "d3", "f4", "c3", "e4",
                            "c4", "f4", "c5", "e4", "c6", "Vb6", "Hc5"]
        summary = replay(policy)
        report = {"prefix": prefix, "A_first": "c6", "illustrative_history": example,
                  "policy": policy, "summary": summary}
        OUT.write_text(json.dumps(report, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert not sys.argv[1:]
        report = json.loads(OUT.read_text(encoding="utf-8"))
        assert report["prefix"] == prefix
        summary = replay(report["policy"])
        assert summary == report["summary"]
    assert report["A_first"] == "c6"
    assert R["BASE"]["REPLAY"](report["illustrative_history"])[:4] == (CELL("c6"), CELL("e4"), 1, (2, 2))
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()

