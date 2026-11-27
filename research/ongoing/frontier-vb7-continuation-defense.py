"""Find bounded, checkable defenses for the unresolved V(b,7) continuations."""
import argparse
import json
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
AUDIT = run_path(str(HERE / "frontier-vb7-tempo-audit.py"))
F = AUDIT["F"]
RACE = run_path(str(HERE / "frontier-relaxed-pawn-bitset.py"))["reachable"]
actions, cell = F["actions"], F["parse_cell"]
unchanged, distances = AUDIT["unchanged"], AUDIT["north_distances"]
separation = AUDIT["displacement"]


class SearchLimit(Exception):
    pass


def state_name(state):
    a, b, turn, stock, layout = state
    square = lambda p: chr(p[0] + 96) + str(p[1])
    return [square(a), square(b), turn, stock,
            [kind + square((column, row)) for kind, column, row in layout]]


def check_separation(state, horizon):
    a, b, turn, _, layout = state
    a_turns = (horizon + int(turn == 0)) // 2
    before_first_jump = min(horizon, separation(a, b) - 1)
    forced_pawn_steps = (before_first_jump + int(turn == 0)) // 2
    return distances(layout)[a] > 2 * a_turns - forced_pawn_steps


def defense(root, horizon, limit, preferred):
    memo = {}
    count = 0

    def store(key, choice, children=()):
        memo[key] = choice, children
        return choice is not None

    def denies(state, left):
        nonlocal count
        if isinstance(state, str):
            return state == "B-wins"
        key = state, left
        if key in memo:
            return memo[key][0] is not None
        count += 1
        if count > limit:
            raise SearchLimit
        if left == 0 or check_separation(state, left) or not RACE(state, left):
            return store(key, {"kind": "relaxation"})

        a, b, turn, stock, layout = state
        actual = dict(actions(state, unchanged))
        if turn == 0:
            if "A-wins" in actual:
                return store(key, None)
            # If A spends a turn on a wall, all such successors refine the
            # current board after a stay. A relaxed exclusion covers them all.
            after_stay = a, b, 1, stock, layout
            omit_walls = stock[0] > 0 and (
                check_separation(after_stay, left - 1) or not RACE(after_stay, left - 1))
            selected = [child for move, child in actual.items()
                        if not omit_walls or move[0] not in "HV"]
            if all(denies(child, left - 1) for child in selected):
                return store(key, {"kind": "all", "wallMovesGrouped": omit_walls}, selected)
            return store(key, None)

        preferred_move = (preferred.get(state) if isinstance(preferred, dict)
                          else preferred if left == horizon else None)

        def rank(item):
            move, child = item
            if move == "B-wins":
                return (True, True, 81, 81, True)
            next_a, next_b, _, _, next_walls = child
            return (False, preferred_move == move,
                    distances(next_walls)[next_a], separation(next_a, next_b),
                    move[0] not in "HV")

        for move, child in sorted(actual.items(), key=rank, reverse=True):
            if denies(child, left - 1):
                return store(key, {"kind": "reply", "move": move}, [child])
        return store(key, None)

    try:
        result = denies(root, horizon)
    except SearchLimit:
        return {"status": "capped", "nodes": limit}
    if not result:
        return {"status": "unproved", "nodes": count}

    todo, seen, proof = [(root, horizon)], set(), []
    for state, left in todo:
        if isinstance(state, str) or (state, left) in seen:
            continue
        seen.add((state, left))
        choice, children = memo[state, left]
        proof.append([state_name(state), left, choice])
        todo.extend((child, left - 1) for child in children)
    return {"status": "candidate", "nodes": count, "proof": proof}


def move_hints(report, extras, root):
    hints = {}
    legal_first = dict(actions(root, unchanged))
    for row in report["expandedHorizons"]["17"]:
        after_a = legal_first[row["start"]]
        hints[after_a] = row["defenderFirst"]
        next_state = dict(actions(after_a, unchanged))[row["defenderFirst"]]
        continuations = dict(actions(next_state, unchanged))
        for move, policy in row["defenderPolicy"].items():
            hints[continuations[move]] = policy["reply"]
    for extra in extras:
        for (a, b, turn, stock, layout), _, decision in extra["proof"]:
            if decision["kind"] != "reply":
                continue
            state = (cell(a), cell(b), turn, tuple(stock),
                     tuple(map(F["parse_wall"], layout)))
            hints[state] = decision["move"]
    return hints


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--cases", type=int, default=12)
    parser.add_argument("--nodes", type=int, default=1000)
    parser.add_argument("--root-horizon", type=int)
    parser.add_argument("--starts", nargs="+")
    parser.add_argument("--skip-starts", type=int, default=0)
    parser.add_argument("--hint-proof", action="append", type=Path, default=[])
    options = parser.parse_args()
    report = json.loads((HERE / "frontier-vb7-tempo-extended.json").read_text("utf-8-sig"))
    shorter = {row["start"]: row for row in report["expandedHorizons"]["15"]}
    recent = report["expandedHorizons"]["17"]
    base = report["case"]["history"]
    root = cell("e1"), cell("e9"), 0, (10, 10), ()
    for move in base:
        root = dict(actions(root, unchanged))[move]
    saved = []
    if options.root_horizon is not None:
        if not 3 <= options.root_horizon <= 40:
            parser.error("The horizon must be between 3 and 40 half-turns.")
        extras = json.loads((HERE / "frontier-vb7-continuation-defense.json").read_text("utf-8"))
        for prior in options.hint_proof:
            extras.extend(record for record in json.loads(prior.read_text("utf-8-sig"))
                          if record["status"] == "candidate")
        hints = move_hints(report, extras, root)
        first_moves = dict(actions(root, unchanged))
        starts = options.starts or list(first_moves)
        for action in starts[options.skip_starts:options.skip_starts + options.cases]:
            child = first_moves[action]
            result = defense(child, options.root_horizon - 1, options.nodes, hints)
            record = {"suffix": [action], "horizon": options.root_horizon - 1, **result}
            saved.append(record)
            print(json.dumps({key: value for key, value in record.items() if key != "proof"}),
                  flush=True)
        options.output.write_text(json.dumps(saved, indent=2) + "\n", encoding="utf-8")
        raise SystemExit

    for row in recent:
        if not row["uncoveredAttackerContinuations"]:
            continue
        first, reply = row["start"], row["defenderFirst"]
        first_child = dict(actions(root, unchanged))[first]
        after_reply = dict(actions(first_child, unchanged))[reply]
        following = dict(actions(after_reply, unchanged))
        preferred = shorter[first]["defenderPolicy"]
        for second in row["uncoveredAttackerContinuations"]:
            suggestion = preferred.get(second, {}).get("reply")
            result = defense(following[second], 14, options.nodes, suggestion)
            record = {"suffix": [first, reply, second], "horizon": 14, **result}
            saved.append(record)
            print(json.dumps({key: value for key, value in record.items() if key != "proof"}),
                  flush=True)
            if len(saved) >= options.cases:
                break
        if len(saved) >= options.cases:
            break
    options.output.write_text(json.dumps(saved, indent=2) + "\n", encoding="utf-8")
