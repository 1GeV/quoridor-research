"""Generate reachable last-wall test roots and verify the shared certificate."""
import argparse
from collections import deque
import json
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
FAMILY = run_path(str(HERE / "254-verify-vd4-hb7-repair-envelope.py"))
ACTIONS, REPLAY, CELL, LOAD = (FAMILY[key] for key in ("ACTIONS", "REPLAY", "CELL", "load"))


def entries(square):
    prefix = LOAD("254-vd4-hb7-repair-envelope-check.json")["prefix"]
    _, fixtures = FAMILY["fixtures"](prefix, "Hc7")
    _, cut_history = fixtures[square]
    prefix = cut_history[:-1]
    before = REPLAY(prefix)
    assert len(prefix) == 57 and before[:4] == (CELL("c7"), CELL(square), 1, (3, 2))
    prepared = {}
    excluded = []
    for wall, reply in sorted(ACTIONS(before).items()):
        if wall[0] not in "HV":
            continue
        if "Vb3" not in ACTIONS(reply):
            excluded.append(wall)
            continue
        history = [*prefix, wall, "Vb3"]
        child = REPLAY(history)
        assert child[:4] == (CELL("c7"), CELL(square), 1, (2, 1))
        prepared[wall] = history
    return {"defender_square": square, "half_turn": 59, "histories": prepared,
            "preparation_illegal": excluded}


def code(state):
    (ax, ay), (bx, by), side = state[:3]
    return 162 * ((ay - 1) * 9 + ax - 1) + 2 * ((by - 1) * 9 + bx - 1) + side


def restricted_actions(state):
    if state[2] == 1:
        return ACTIONS(state)
    a, b, turn, (stock_a, stock_b), layout = state
    return {name: child if isinstance(child, str) else (*child[:3], (stock_a, stock_b), child[4])
            for name, child in ACTIONS((a, b, turn, (0, stock_b), layout)).items()}


def verify(certificate):
    roots = entries(certificate["defender_square"])
    variants = certificate["group"]
    assert variants and len(variants) == len(set(variants))
    horizon = certificate["horizon"]
    assert type(horizon) is int and 0 < horizon <= 24
    live = {(position, remaining): choice for position, remaining, choice in certificate["live"]}
    assert len(live) == len(certificate["live"])
    checked = {}
    all_live = set()
    for variant in variants:
        state = REPLAY(roots["histories"][variant])
        policies = certificate["spent"][variant]
        spent = {last: {position: (rank, choice) for position, rank, choice in rows}
                 for last, rows in policies.items()}
        assert all(len(spent[last]) == len(rows) for last, rows in policies.items())
        queue = deque([(None, state, horizon)])
        seen = set()
        edges = 0
        wall_closes = False
        while queue:
            last, state, ceiling = queue.popleft()
            state_id = code(state)
            if last is None:
                rank, choice = ceiling, live[state_id, ceiling]
                all_live.add((state_id, ceiling))
                assert state[3] == (2, 1)
            else:
                assert state[3] == (2, 0)
                rank, choice = spent[last][state_id]
                assert rank <= ceiling
            assert type(rank) is int and rank > 0
            key = last, state_id, rank
            if key in seen:
                continue
            seen.add(key)
            actions = restricted_actions(state)
            if state[2] == 0:
                assert choice in actions and choice[0] not in "HV"
                actions = {choice: actions[choice]}
            else:
                assert choice is None and actions
            for label, child in actions.items():
                edges += 1
                if isinstance(child, str):
                    assert child == "A-wins"
                elif label[0] in "HV":
                    assert last is None and state[2] == 1
                    wall_closes = True
                    queue.append((label, child, rank - 1))
                else:
                    queue.append((last, child, rank - 1))
        assert wall_closes
        assert {(label, state_id) for label, state_id, _ in seen if label is not None} == {
            (label, state_id) for label, rows in spent.items() for state_id in rows
        }
        checked[variant] = {"states": len(seen), "transitions": edges,
                            "spent_layouts": len(spent),
                            "live_policy_rows": sum(last is None for last, _, _ in seen)}
    assert set(certificate["spent"]) == set(variants)
    assert all_live == live.keys()
    return {"verified_variants": checked, "shared_live_policy_rows": len(live),
            "win_by_half_turn": roots["half_turn"] + horizon}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixtures")
    parser.add_argument("--verify", type=Path)
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError("Run with assertions enabled.")
    if args.fixtures and not args.verify:
        result = entries(args.fixtures)
    elif args.verify and not args.fixtures:
        result = verify(json.loads(args.verify.read_text(encoding="utf-8-sig")))
    else:
        parser.error("supply exactly one of --fixtures or --verify")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
