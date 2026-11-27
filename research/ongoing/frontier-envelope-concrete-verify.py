"""Expand and replay an envelope policy on the full concrete game graph."""
from collections import deque
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
F = run_path(str(HERE / "frontier-verify.py"))


def identity(*state):
    return state


def verify(case, result, limit):
    assert result["win"] is True and result["name"] == case["name"]
    for key in ("initial", "history", "position", "reserves"):
        assert case[key] == result[key]
    attacker, horizon = result["attacker"], result["horizon"]
    assert type(attacker) is int and attacker in (0, 1)
    assert type(horizon) is int and horizon > 0
    stocks = tuple(case["initial"])
    assert len(stocks) == 2 and all(type(x) is int and 0 <= x <= 10 for x in stocks)
    # Keep the board orientation because the policy uses literal move labels.
    root = (F["parse_cell"]("e1"), F["parse_cell"]("e9"), 0, stocks, ())
    for move in case["history"]:
        assert isinstance(root, tuple)
        root = dict(F["actions"](root, identity))[move]
    a, b, turn, stocks, layout = root
    assert [a, b] == list(map(F["parse_cell"], case["position"][:2]))
    assert "AB"[turn] == case["position"][2] and list(stocks) == case["reserves"]
    entry = frozenset(root[4])
    visible = set(map(F["parse_wall"], result["visibleWalls"]))
    policy = {}
    for pa, pb, side, sa, sb, hidden, left, extra, action in result["proof"]:
        key = (F["parse_cell"](pa), F["parse_cell"](pb), side, sa, sb, hidden, left,
               tuple(map(F["parse_wall"], extra)))
        assert key not in policy, "Duplicate policy row"
        policy[key] = action

    todo, seen = deque([(root, horizon)]), {(root, horizon)}
    moves_checked = finishes = hidden_walls = choices_after_hidden = 0
    while todo:
        state, left = todo.popleft()
        a, b, turn, stocks, layout = state
        added = set(layout) - entry
        hidden = bool(added - visible)
        visible_added = tuple(sorted(added & visible, key=F["wall_index"]))
        key = a, b, turn, *stocks, hidden, left, visible_added
        assert key in policy, f"Missing policy for {key}"
        choice = policy[key]
        moves = dict(F["actions"](state, identity))
        if turn == attacker:
            if choice == "goal":
                choice = F["TERMINALS"][turn]
            assert choice in moves, f"Illegal concrete attacker move {choice} at {state}"
            choices_after_hidden += bool(hidden and choice[0] in "HV")
            moves = {choice: moves[choice]}
        else:
            assert choice is None and moves
        for action, child in moves.items():
            moves_checked += 1
            if action[0] in "HV" and F["parse_wall"](action) not in visible:
                assert turn != attacker
                hidden_walls += 1
            if isinstance(child, str):
                assert child == F["TERMINALS"][attacker], "Defender can reach goal"
                finishes += 1
                continue
            assert left > 1, "Policy fails to reach goal within horizon"
            next_node = child, left - 1
            if next_node in seen:
                continue
            if len(seen) >= limit:
                raise RuntimeError("Concrete replay hit its state cap")
            seen.add(next_node)
            todo.append(next_node)

    return {"winner": "AB"[attacker], "bound": horizon, "states": len(seen),
            "transitions": moves_checked, "winningTerminals": finishes,
            "hiddenConcreteWallReplies": hidden_walls,
            "attackerWallRepliesAfterHidden": choices_after_hidden}


if __name__ == "__main__":
    if sys.flags.optimize:
        raise RuntimeError("Run without Python optimization")
    cases, results = (json.loads(Path(f).read_text(encoding="utf-8-sig")) for f in sys.argv[1:3])
    positive = {r["name"]: r for r in results["results"] if r["win"] is True}
    assert positive, "No policy to replay"
    trusted = {c["name"]: c for c in cases}
    assert positive.keys() <= trusted.keys(), "Positive result missing its trusted case"
    print(json.dumps({name: verify(trusted[name], policy, 50000)
                      for name, policy in positive.items()}, indent=2))
