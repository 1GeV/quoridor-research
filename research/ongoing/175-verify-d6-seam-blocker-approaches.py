"""Verify bounded routes to c5 at the four early seam blockers."""
from collections import Counter, deque
from functools import lru_cache
import json
from pathlib import Path
from runpy import run_path
import sys
from time import perf_counter

HERE = Path(__file__).resolve().parent
SEAM = run_path(str(HERE / "174-verify-d6-d5-first-seam.py"))
MODEL = SEAM["PREVIOUS"]["PREVIOUS"]["SEARCH"]
GEOMETRY = MODEL["PREVIOUS"]
ACTIONS, CELL, NAME, REPLAY, load, GRAPH, RULES = (
    SEAM[key] for key in ("ACTIONS", "CELL", "NAME", "REPLAY", "load", "GRAPH", "RULES")
)
TARGET = CELL("c5")
WALLS = ("Ve3", "Vd5", "Ve4", "Vf3", "Vf4", "Hd3", "Hd4", "Hc3", "Vd4", "Vc2",
         "Hc4", "Hc5", "Hd5", "Vd6", "Vb3", "Hb3", "Vb4", "He3")
MOVES = ("d4", "e5", "d6", "e4", "Ve3", "Vd5", "Ve4", "Vf3", "Vf4", "Hd3", "Hd4",
         "Hc3", "Vd4", "e6", "d3", "f5", "d7", "e3", "c3")
OUTPUT = HERE / "175-d6-seam-blocker-approaches-check.json"


@lru_cache(maxsize=512)
def target_distances(board):
    steps = GEOMETRY["geometry"](board)[0]
    distance = {TARGET: 0}
    pending = deque(distance)
    while pending:
        point = pending.popleft()
        for dest in steps[point]:
            if dest not in distance and dest[1] != 9:
                distance[dest] = distance[point] + 1
                pending.append(dest)
    return distance


class BudgetExceeded(Exception):
    pass


class Discover:
    def __init__(self, seconds):
        self.deadline = perf_counter() + seconds
        self.positions = 0
        self.path_nodes = 0
        self.leaf_cache = {}
        self.failed_replies = Counter()

    def budget(self):
        if (self.positions > 10000 or self.path_nodes > 180000
                or perf_counter() > self.deadline):
            raise BudgetExceeded

    def route(self, state):
        a, b, turn, stocks, board = state
        distances = target_distances(board)
        cap = 11
        if distances.get(a, 81) > cap:
            return None
        steps, adjacency, _, horizontal, vertical, _ = GEOMETRY["geometry"](board)
        masks = GEOMETRY["MASK"]
        project = GEOMETRY["advance"]
        unsafe = GEOMETRY["unsafe"]
        combine = GEOMETRY["overlay"]
        goal_b = GEOMETRY["GOALS"][1]
        possible = masks[b]
        forbidden = (0, 0)
        if turn:
            if stocks[1]:
                forbidden = unsafe(board, a, possible)
            possible = project(possible, a, adjacency, horizontal, vertical)

        def visit(point, defenders, excluded, visited, remaining):
            self.path_nodes += 1
            if self.path_nodes % 128 == 0:
                self.budget()
            if defenders & (masks[point] | goal_b):
                return None
            candidates = sorted(steps[point], key=lambda q: (distances.get(q, 81), q))
            for next_point in candidates:
                if distances.get(next_point, 81) >= remaining:
                    continue
                if masks[next_point] & (defenders | visited):
                    continue
                direction, bit = GEOMETRY["EDGE_MASK"][GRAPH["EDGE"](point, next_point)]
                if excluded[direction] & bit:
                    continue
                if next_point == TARGET:
                    return (point, next_point)
                more = combine(excluded, unsafe(board, next_point, defenders)) if stocks[1] else excluded
                future = project(defenders, next_point, adjacency, horizontal, vertical)
                path = visit(next_point, future, more, visited | masks[next_point], remaining - 1)
                if path:
                    return (point, *path)
            return None

        return visit(a, possible, forbidden, masks[a], cap)

    def leaf(self, state):
        self.positions += 1
        self.budget()
        if state in self.leaf_cache:
            return self.leaf_cache[state]
        if state[0] == TARGET:
            return {"arrived": True}
        route = self.route(state)
        if route:
            out = {"wall": None, "route": " ".join(map(NAME, route))}
            self.leaf_cache[state] = out
            return out
        a, b, _, stocks, board = state
        if stocks[0]:
            candidates = MODEL["wall_candidates"](board)
            for wall in WALLS:
                entry = candidates.get(wall)
                if entry is None:
                    continue
                changed, a_goal, b_goal = entry
                masks = GEOMETRY["MASK"]
                if not (a_goal & masks[a] and b_goal & masks[b]):
                    continue
                trial = a, b, 1, (stocks[0] - 1, stocks[1]), changed
                route = self.route(trial)
                if route:
                    out = {"wall": wall, "route": " ".join(map(NAME, route))}
                    self.leaf_cache[state] = out
                    return out
        self.leaf_cache[state] = None
        return None

    def solve(self, state, depth):
        result = self.leaf(state)
        if result is not None or not depth:
            return result
        moves = MODEL["fast_actions"](state)
        choices = tuple(dict.fromkeys(MOVES + tuple(sorted(k for k in moves if k[0] not in "HV"))))
        candidates = []
        for action in choices:
            if action not in moves:
                continue
            after = moves[action]
            if action == "A-wins":
                return {"action": action}
            if after[0] == TARGET:
                return {"action": action}
            replies = MODEL["fast_actions"](after)
            if "B-wins" in replies:
                continue
            branches, gaps = {}, []
            for reply in sorted(replies, key=lambda x: (x[0] in "HV", x)):
                proof = self.leaf(replies[reply])
                if proof:
                    branches[reply] = proof
                else:
                    gaps.append(reply)
                    if len(gaps) > (6 if depth > 1 else 0):
                        self.failed_replies[action, reply] += 1
                        break
            else:
                if not gaps:
                    return {"action": action, "replies": branches}
                candidates.append((len(gaps), action, branches, gaps, replies))
        for _, action, branches, gaps, replies in sorted(candidates):
            for reply in gaps:
                proof = self.solve(replies[reply], depth - 1)
                if not proof:
                    break
                branches[reply] = proof
            else:
                return {"action": action, "replies": branches}
        return None


def verify(state, policy, counts):
    assert state[2] == 0
    if "arrived" in policy:
        assert state[0] == TARGET
        return 0
    if "route" in policy:
        route = policy["route"]
        path = GRAPH["path_cells"](route)
        assert path[-1] == TARGET
        if wall := policy["wall"]:
            state = ACTIONS(state)[wall]
        SEAM["check_approach"](state, route)
        counts["route_leaves"] += 1
        return 2 * (len(path) - 1) - 1 + 2 * bool(wall)
    action = policy["action"]
    successor = ACTIONS(state)[action]
    if action == "A-wins" or successor[0] == TARGET:
        assert policy == {"action": action}
        return 1
    replies = ACTIONS(successor)
    assert replies and "B-wins" not in replies
    assert replies.keys() == policy["replies"].keys()
    counts["exact_replies"] += len(replies)
    return 2 + max(verify(replies[key], child, counts)
                   for key, child in policy["replies"].items())


def main():
    assert sys.flags.optimize == 0
    prefix = load(SEAM["OUTPUT"].name)["prefix"]
    cases = {key: REPLAY(prefix + [key]) for key in SEAM["OBSTRUCTIONS"]}
    generate = sys.argv[1:] == ["--generate"]
    if generate:
        proofs = {}
        for key, state in cases.items():
            probe = Discover(10)
            try:
                policy = probe.solve(state, 2)
            except BudgetExceeded:
                policy = None
            if policy:
                counts = Counter()
                proofs[key] = {"policy": policy, "bound": 42 + verify(state, policy, counts)}
            print(key, policy and policy.get("action", policy.get("wall")),
                  probe.positions, probe.path_nodes, probe.failed_replies.most_common(6), flush=True)
    else:
        assert not sys.argv[1:]
        proofs = load(OUTPUT.name)["proofs"]
    counts = Counter()
    for key, record in proofs.items():
        assert record["bound"] == 42 + verify(cases[key], record["policy"], counts)
    result = {"prefix": prefix, "proofs": proofs,
              "open": sorted(cases.keys() - proofs.keys()), "checks": dict(counts)}
    if generate:
        OUTPUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert load(OUTPUT.name) == result
    print("Certified approaches", sorted(proofs), "open", result["open"], dict(counts))


if __name__ == "__main__":
    main()
