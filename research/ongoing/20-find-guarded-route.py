"""Find the fixed-route certificates of Stage 20 on two reachable positions."""
from collections import deque
from pathlib import Path
from runpy import run_path
import json

board = run_path(str(Path(__file__).with_name("12-verify-protected-path.py")))
cell, move_prefix, deleted, edge, distances, goal_distance, compatible, SLOTS, EDGES, NEIGHBORS = (
    board[name] for name in ("cell", "move_prefix", "deleted", "edge", "distances",
                             "goal_distance", "compatible", "SLOTS", "EDGES", "NEIGHBORS")
)


def guarded_route(walls, runner, opponent, opponent_first, exempt_first):
    closed = deleted(walls)
    distance_from_opponent = distances(opponent, closed)
    opposing_goal_distance = goal_distance(opponent, 1, closed)
    assert opposing_goal_distance is not None
    maximum_length = opposing_goal_distance - opponent_first
    trials = {}
    for wall in SLOTS:
        if compatible(wall, walls):
            after = deleted((*walls, wall))
            visit = set()
            for x in range(1, 10):
                visit.update(distances((x, 9), after))
            trials[wall] = visit

    def can_depart(point, index):
        opp_distance = distance_from_opponent.get(point)
        return opp_distance is None or opp_distance > index + opponent_first + 1

    if not can_depart(runner, 0):
        return None
    parent, index = {runner: None}, {runner: 0}
    queue = deque([runner])
    while queue:
        source = queue.popleft()
        length = index[source] + 1
        if length > maximum_length:
            continue
        for target in NEIGHBORS[source]:
            if target in parent or edge(source, target) in closed:
                continue
            if not (exempt_first and not opponent_first and index[source] == 0):
                if any(edge(source, target) in EDGES[wall] and source in reaches_goal
                       for wall, reaches_goal in trials.items()):
                    continue
            if target[1] == 9:
                path = [target, source]
                while parent[path[-1]] is not None:
                    path.append(parent[path[-1]])
                return path[::-1]
            if can_depart(target, length):
                parent[target] = source
                index[target] = length
                queue.append(target)
    return None


def main():
    travel = [("e2", "f9"), ("e3", "g9"), ("e4", "h9"),
              ("e5", "h8"), ("e6", "h7"), ("e7", "i7")]
    later_supports = [(("H", 3, 8), ("H", 6, 8))]
    all_supports = [(("H", 3, 7), ("H", 6, 7))] + later_supports
    expected = list(map(cell, ("e7", "e8", "e9")))
    results = {}
    for label, setup in (("both_steps_guarded", all_supports), ("first_step_exemption", later_supports)):
        pawns, walls, reserves = move_prefix(setup + travel)
        plain = guarded_route(walls, *pawns, False, False)
        exempt = guarded_route(walls, *pawns, False, True)
        assert exempt == expected
        assert plain == (expected if label == "both_steps_guarded" else None)
        results[label] = {"reserves": reserves, "both_edges_checked": plain, "first_edge_exempt": exempt}
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()

