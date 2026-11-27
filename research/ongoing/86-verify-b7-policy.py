"""Verify the b7 policy for both exact V(c,7)/V(c,8) roof continuations."""
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
REF = run_path(str(HERE / "frontier-verify.py"))
CELL = REF["parse_cell"]
MOVABLE = REF["movable"]
CLOSED = REF["closed"]
SECOND_CUTS = {"Ha8": "Vb8", "Hb8": "Va8", "Va8": "Hb8", "Vb7": "Ha8", "Vb8": "Ha8"}
EXCEPTIONS = {"Ha7", "Hb7"} | SECOND_CUTS.keys()


def identity(*args):
    return args


def actions(state):
    return dict(REF["actions"](state, identity))


def replay(history):
    state = CELL("e1"), CELL("e9"), 0, (10, 10), ()
    for action in history:
        state = actions(state)[action]
        assert isinstance(state, tuple)
    return state


def finish_available(state):
    if isinstance(state, str):
        return state == "A-wins"
    a, b, side, _, layout = state
    assert side == 0
    return any(square[1] == 9 for square in MOVABLE(a, b, CLOSED(layout)))


def finish_after_b8(state):
    assert state[0] == CELL("b8") and state[2] == 1
    direct = detours = final_replies = 0
    for reply, after_reply in actions(state).items():
        if finish_available(after_reply):
            direct += 1
            continue
        detour = {"Ha8": "c8", "Hb8": "a8"}.get(reply)
        if detour is None:
            return False, [reply, "no immediate finish"], ()
        assert isinstance(after_reply, tuple)
        a, b, side, stock, layout = after_reply
        detour_child = actions((a, b, side, (0, 0), layout)).get(detour)
        if detour_child is None:
            return False, [reply, detour, "illegal"], ()
        assert isinstance(detour_child, tuple)
        detours += 1
        after_detour = (*detour_child[:3], stock, layout)
        for last_reply, child in actions(after_detour).items():
            final_replies += 1
            if not finish_available(child):
                return False, [reply, detour, last_reply, "no immediate finish"], ()
    return True, [], (direct, detours, final_replies)


def verify_deadline_cuts(origin):
    replies = actions(origin)
    delayed = {}
    for first, second in SECOND_CUTS.items():
        before_cut = actions(replies[first])["b8"]
        a, b, side, stocks, layout = actions(before_cut)[second]
        assert (a, b, side, stocks) == (CELL("b8"), CELL("b4"), 0, (4, 3))
        blocked = CLOSED(layout)
        neighbors = REF["NEIGHBORS"]
        edge = REF["edge"]
        frontier = {a}
        for _ in range(2):
            frontier = {q for p in frontier for q in neighbors[p] if edge(p, q) not in blocked}
            assert all(q[1] != 9 for q in frontier)
        delayed[first] = [first, "b8", second]
    return delayed


def main():
    assert not sys.flags.optimize
    histories = json.loads((HERE / "roof-vc78-after-wall-cut-cases.json").read_text(encoding="utf-8-sig"))
    reports = []
    for entry, (first_turn, expected_legal) in zip(histories, ((53, 92), (49, 94)), strict=True):
        assert entry["history"][-3:] == ["c4", "b8", "Ha8"]
        history = entry["history"][:-3]
        origin = replay(history)
        assert len(history) == first_turn and origin[:4] == (CELL("b7"), CELL("b4"), 1, (4, 5))
        legal = actions(origin)
        assert len(legal) == expected_legal and all(isinstance(t, tuple) for t in legal.values())
        failures, covered = {}, []
        checked = [0, 0, 0]
        for move, child in legal.items():
            a, b, side, stocks, layout = child
            assert a == CELL("b7") and side == 0
            b8 = actions((a, b, side, (0, 0), layout)).get("b8")
            if b8 is None:
                failures[move] = ["b8", "illegal"]
                continue
            success, witness, counts = finish_after_b8((*b8[:3], stocks, layout))
            if success:
                covered.append(move)
                checked = [x + y for x, y in zip(checked, counts, strict=True)]
            else:
                failures[move] = ["b8", *witness]
        assert set(failures) == EXCEPTIONS
        reports.append({"case": entry["name"], "exact_history": history, "stocks": [4, 5],
                        "B_to_move": ["b7", "b4"], "at_half_turn": first_turn + 1,
                        "legal_first_replies": len(legal), "covered_first_replies": len(covered),
                        "covered_labels": covered, "policy_counterlines": failures,
                        "cuts_excluding_any_finish_in_two_further_A_turns": verify_deadline_cuts(origin),
                        "later_B_replies_with_immediate_finish": checked[0],
                        "later_B_replies_requiring_detour": checked[1],
                        "last_B_replies_checked": checked[2],
                        "A_win_bound_after_covered_reply": 5})
    report = {"results": reports}
    (HERE / "86-b7-policy-replay.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    for case in reports:
        print({k: v for k, v in case.items() if k not in {"exact_history", "covered_labels"}})


if __name__ == "__main__":
    main()
