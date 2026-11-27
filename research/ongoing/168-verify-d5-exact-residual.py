"""Discover and replay exact branches on the residual d5 wall-pair frontier."""
from collections import Counter, deque
from functools import lru_cache
import json
from pathlib import Path
from runpy import run_path
import sys
from time import perf_counter

HERE = Path(__file__).resolve().parent
PRIOR = run_path(str(HERE / "167-verify-d5-four-major-references.py"))
GROUP = PRIOR["GROUP"]
GRAPH, RULES, CELL, NAME, REPLAY, load, ACTIONS = (
    GROUP[key] for key in ("GRAPH", "RULES", "CELL", "NAME", "REPLAY", "load", "ACTIONS")
)
MASKS = PRIOR["TRANSFER"]["REFERENCE"]["MASKS"]
MASK, GOALS, EDGE_MASK, SLOT_MASK, EAST_MASK, NORTH_MASK, goal_component, wall_mask, overlay = (
    MASKS[key] for key in ("MASK", "GOALS", "EDGE_MASK", "SLOT_MASK", "EAST_MASK",
                           "NORTH_MASK", "goal_component", "wall_mask", "overlay")
)
OUT = HERE / "168-d5-exact-residual-check.json"
PREFERRED = ("c6", "b5", "c4", "d5", "c7", "b6", "c3", "b4", "d4",
             "Ha7", "Ha8", "Vb8", "Va7", "Hb7", "Hb8", "Va8", "Vb7", "Vd3", "Vc4",
             "Vb4", "Vb5", "Vb6", "Va4", "Va6", "Hc4", "Hd4", "Vd4", "Vd5")
WALLS = tuple(dict.fromkeys([key for key in PREFERRED if key[0] in "HV"] +
                            list(PRIOR["PROBE"]["GUARDS"])))
DOUBLE_CUTS = ("Hc5/Vb4", "Hc5/Vb5")


@lru_cache(maxsize=512)
def geometry(board):
    closed = RULES["closed"](board)
    steps = {p: tuple(sorted(GRAPH["neighbors"](p, closed))) for p in MASK}
    distances = {p: 0 for p in MASK if p[1] == 9}
    queue = deque(distances)
    while queue:
        current = queue.popleft()
        for neighbor in steps[current]:
            if neighbor in distances:
                continue
            distances[neighbor] = distances[current] + 1
            queue.append(neighbor)
    steps = {p: tuple(sorted(row, key=lambda q: (distances.get(q, 81), q)))
             for p, row in steps.items()}
    adjacency = {point: sum(MASK[q] for q in row) for point, row in steps.items()}
    deleted = wall_mask(closed)
    return steps, adjacency, distances, EAST_MASK & ~deleted[0], NORTH_MASK & ~deleted[1], deleted


@lru_cache(maxsize=512)
def cuts(board):
    deleted = geometry(board)[-1]
    trials = []
    for (orientation, x, y), _ in RULES["wall_layouts"](board):
        attack = SLOT_MASK[orientation + NAME((x, y))]
        changed = overlay(deleted, attack)
        trials.append((attack, goal_component(changed, 9), goal_component(changed, 1)))
    return tuple(trials)


@lru_cache(maxsize=20000)
def unsafe(board, a, defenders):
    a_bit = MASK[a]
    west_east, north_south = 0, 0
    for (first, second), a_goals, b_goals in cuts(board):
        if a_bit & a_goals and defenders & b_goals:
            west_east |= first
            north_south |= second
    return west_east, north_south


def advance(defenders, a, adjacency, horizontal, vertical):
    projected = (((defenders & horizontal) << 1) | ((defenders >> 1) & horizontal)
                 | ((defenders & vertical) << 9) | ((defenders >> 9) & vertical))
    if defenders & adjacency[a]:
        projected |= adjacency[a]
    return defenders | (projected & ~MASK[a])


class BudgetReached(Exception):
    pass


class Discovery:
    def __init__(self, seconds, route_nodes, branches):
        self.until = perf_counter() + seconds
        self.route_nodes = route_nodes
        self.branches = branches
        self.counts = Counter()
        self.failed = set()

    def route(self, board, a, b, b_stock, cap, after_wall):
        steps, adjacency, distances, horizontal, vertical, _ = geometry(board)
        if distances.get(a, 81) > cap:
            return None
        defenders = MASK[b]
        forbidden = (0, 0)
        if after_wall:
            if b_stock:
                forbidden = unsafe(board, a, defenders)
            defenders = advance(defenders, a, adjacency, horizontal, vertical)

        def visit(point, possible, prohibited, visited, remaining):
            self.counts["route_nodes"] += 1
            if self.counts["route_nodes"] > self.route_nodes:
                raise BudgetReached
            if self.counts["route_nodes"] % 128 == 0 and perf_counter() > self.until:
                raise BudgetReached
            if possible & (GOALS[1] | MASK[point]):
                return None
            for dest in steps[point]:
                if distances.get(dest, 81) >= remaining or MASK[dest] & (possible | visited):
                    continue
                direction, bit = EDGE_MASK[GRAPH["EDGE"](point, dest)]
                if prohibited[direction] & bit:
                    continue
                if dest[1] == 9:
                    return (point, dest)
                more = overlay(prohibited, unsafe(board, dest, possible)) if b_stock else prohibited
                future = advance(possible, dest, adjacency, horizontal, vertical)
                suffix = visit(dest, future, more, visited | MASK[dest], remaining - 1)
                if suffix:
                    return (point, *suffix)
            return None

        return visit(a, defenders, forbidden, MASK[a], cap)

    def leaf(self, state, cap=10):
        a, b, turn, stocks, board = state
        assert not turn
        path = self.route(board, a, b, stocks[1], cap, False)
        if path is not None:
            return [None, " ".join(map(NAME, path))]
        if stocks[0]:
            for wall in WALLS:
                changed = PRIOR["PROBE"]["wall"](a, board, {b}, wall)
                if changed is None:
                    continue
                path = self.route(changed, a, b, stocks[1], cap - 1, True)
                if path is not None:
                    return [wall, " ".join(map(NAME, path))]
        return None

    def solve(self, state, depth, forced=None):
        self.counts["positions"] += 1
        if self.counts["positions"] > self.branches or perf_counter() > self.until:
            raise BudgetReached
        if (state, depth, forced) in self.failed:
            return None
        if forced is None:
            leaf = self.leaf(state)
            if leaf is not None:
                return {"finish": leaf}
        if not depth:
            self.failed.add((state, depth, forced))
            return None
        actions = ACTIONS(state)
        if "A-wins" in actions and forced is None:
            return {"action": "A-wins"}
        moves = ((forced,) if forced else tuple(dict.fromkeys(
            PREFERRED + tuple(sorted(key for key in actions if key[0] not in "HV")))))
        for action in moves:
            if action not in actions:
                continue
            replies = ACTIONS(actions[action])
            if "B-wins" in replies:
                continue
            branches = {}
            order = sorted(replies, key=lambda key: (
                key not in ("Ha7", "Hb7", "Hb8", "Ha8", "Vb4", "Vb5", "Hc5", "Vc4", "Vb6", "Vb7"),
                key[0] in "HV", key))
            for reply in order:
                policy = self.solve(replies[reply], depth - 1)
                if policy is None:
                    if depth >= 2:
                        self.counts[f"blocked/{action}/{reply}"] += 1
                    break
                branches[reply] = policy
            else:
                return {"action": action, "replies": branches}
        self.failed.add((state, depth, forced))
        return None


def check(state, policy, counts):
    a, b, turn, stocks, board = state
    assert turn == 0
    if "finish" in policy:
        assert policy.keys() == {"finish"}
        wall, route = policy["finish"]
        path = GRAPH["path_cells"](route)
        assert path[0] == a
        assert stocks[0] >= bool(wall)
        defenders = {b}
        if wall:
            changed = PRIOR["PROBE"]["wall"](a, board, defenders, wall)
            assert changed is not None
            if stocks[1]:
                GRAPH["check_cuts"](changed, GRAPH["path_edges"](path), a, defenders)
            defenders = GRAPH["project"](defenders, a, RULES["closed"](changed))
            board = changed
        GRAPH["verify_finish"](board, path, defenders, bool(stocks[1]))
        counts["route_leaves"] += 1
        return 2 * len(path) - 3 + 2 * bool(wall)
    action = policy["action"]
    actions = ACTIONS(state)
    if action == "A-wins":
        assert actions[action] == "A-wins" and policy.keys() == {"action"}
        counts["direct_goal"] += 1
        return 1
    assert policy.keys() == {"action", "replies"}
    replies = ACTIONS(actions[action])
    assert replies and "B-wins" not in replies and replies.keys() == policy["replies"].keys()
    counts["exact_replies"] += len(replies)
    return 2 + max(check(child, policy["replies"][reply], counts)
                   for reply, child in replies.items())


def fixtures():
    previous = load(PRIOR["OUTPUT"].name)
    prefix = previous["prefix"]
    root = REPLAY(prefix)
    assert len(prefix) == 41 and root[:4] == (CELL("d5"), CELL("f4"), 1, (4, 5))
    histories, states, first_replies = {}, {}, {}
    for first, first_state in ACTIONS(root).items():
        if first[0] not in "HV" or first in {"Vc4", "Va7"}:
            continue
        for second, child in ACTIONS(ACTIONS(first_state)["c5"]).items():
            if second[0] not in "HV" or second == "Vc4":
                continue
            key = "/".join(sorted((first, second)))
            assert child[:4] == (CELL("c5"), CELL("f4"), 0, (4, 3))
            if key in states:
                assert child == states[key]
            states[key] = child
            histories[key] = prefix + [first, "c5", second]
            first_replies.setdefault(key, []).append(first)
    remaining = previous["remaining_pairs"]
    assert len(states) == 3890 and len(remaining) == 94
    return previous, {key: states[key] for key in remaining}, histories, first_replies


def main():
    assert sys.flags.optimize == 0
    previous, states, histories, first_replies = fixtures()
    generate = len(sys.argv) > 1 and sys.argv[1] == "--generate"
    if generate:
        results = load(OUT.name)["proofs"] if OUT.exists() else {}
        targets = sys.argv[2:] or list(DOUBLE_CUTS) + [
            key for key in states if key not in DOUBLE_CUTS]
        total_time = perf_counter() + 115
        for key in targets:
            if key in results:
                continue
            seconds = min(total_time - perf_counter(), 12 if key in DOUBLE_CUTS else 3)
            if seconds <= 0:
                break
            budget = Discovery(seconds, 250000, 12000)
            try:
                if key == "Hc5/Vb4":
                    plan = budget.solve(states[key], 2, forced="Vd3")
                else:
                    plan = budget.solve(states[key], 1)
            except BudgetReached:
                plan = None
            if plan is None:
                print("Open", key, budget.counts.most_common(7), flush=True)
                continue
            assert REPLAY(histories[key]) == states[key]
            counts = Counter()
            limit = 44 + check(states[key], plan, counts)
            results[key] = {"history": histories[key], "policy": plan, "deadline": limit}
            print("Solved", key, plan.get("action", plan.get("finish")), limit, flush=True)
    else:
        assert not sys.argv[1:]
        saved = load(OUT.name)
        results = saved["proofs"]

    counts = Counter()
    for key, record in sorted(results.items()):
        assert record["history"] == histories[key] and REPLAY(record["history"]) == states[key]
        assert record["deadline"] == 44 + check(states[key], record["policy"], counts)
    remaining = sorted(states.keys() - results.keys())
    open_first = Counter(first for key in remaining for first in first_replies[key])
    result = {"prefix": previous["prefix"], "proofs": results, "remaining_pairs": remaining,
              "unresolved_by_first_wall": dict(sorted(open_first.items())),
              "fully_covered_first_actions": 95 - len(open_first),
              "total_covered_pairs": 3890 - len(remaining), "checks": dict(counts)}
    if generate:
        OUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert saved == result
    print("Certified", len(results), "additional pairs", len(remaining), "remain.",
          result["fully_covered_first_actions"], "of 95 first actions covered.", dict(counts))


if __name__ == "__main__":
    main()
