"""Compute the largest static set in the Stage 28 sufficient test."""
from pathlib import Path
from runpy import run_path
import json

board = run_path(str(Path(__file__).with_name("12-verify-protected-path.py")))
NEIGHBORS, edge, movable, move_prefix, deleted, cell = (
    board[n] for n in ("NEIGHBORS", "edge", "movable", "move_prefix", "deleted", "cell")
)


def distance_to(goal_row, graph):
    queue = [(x, goal_row) for x in range(1, 10)]
    distances = dict.fromkeys(queue, 0)
    for p in queue:
        for q in graph[p]:
            if q not in distances:
                distances[q] = distances[p] + 1
                queue.append(q)
    return distances


def closure(removed):
    graph = {p: [q for q in neighbors if edge(p, q) not in removed]
             for p, neighbors in NEIGHBORS.items()}
    d1 = distance_to(1, graph)
    d9 = distance_to(9, graph)
    qset = {b for b in d1 if b[1] > 1 and all(d9.get(z, float("inf")) > d1[b] for z in graph[b])}
    sizes = [len(qset)]
    while True:
        choices = {}
        for b in qset:
            for q in graph[b]:
                if d1[q] != d1[b] - 1 or q[1] > b[1]:
                    continue
                if q[1] != 1 and q not in qset:
                    continue
                raw = list(movable(b, q, removed))
                jumps = [z for z in raw if z in graph[q]]
                # Ordinary moves are adjacent to b. In a grid graph a common
                # neighbor of b and q is impossible because b and q are adjacent.
                for z in jumps:
                    if z[1] <= b[1] and (z[1] == 1 or z in qset):
                        choices[b] = (q, z)
                        break
                if b not in choices and q[1] == 1 and graph[q] == [b]:
                    choices[b] = (q, None)
                if b in choices:
                    break
        if choices.keys() == qset:
            return d1, d9, choices, sizes
        qset = set(choices)
        sizes.append(len(qset))


def check(rounds):
    pawns, walls, reserves = move_prefix(rounds)
    a, b = pawns
    assert reserves == [0, 0]
    assert (a, b) == (cell("e5"), cell("e4"))
    d1, d9, choices, sizes = closure(deleted(walls))
    return {"wall_count": len(walls), "pivot": ["e5", "e4", "A"], "A_distance": d9[a],
            "B_distance": d1[b], "Q_sizes": sizes, "B_in_Q": b in choices,
            "B_win_certified": b in choices and d1[b] < d9[a]}


def paired(labels):
    pairs = []
    for label in labels:
        kind, x, y = label[0], ord(label[1]) - 96, int(label[2])
        pairs.append(((kind, x, y), (kind, x, 9-y)))
    return pairs


def main():
    entry_rounds = [("e2", "e8"), ("e3", "e7"), ("e4", "e6"), ("e5", "e4")]
    # Mix horizontal and vertical walls away from the central file.
    mixed = paired(["Ha1", "Ha2", "Ha3", "Ha4", "Vg1", "Vg3", "Vf1", "Vf3", "Vh1", "Vh3"])
    mixed_check = check(mixed + entry_rounds)
    assert mixed_check["B_win_certified"]
    # Replace the last B wall with a different slot.
    asymmetric = mixed[:-1] + [(mixed[-1][0], ("V", 5, 1))]
    asymmetric_check = check(asymmetric + entry_rounds)
    assert asymmetric_check["B_win_certified"]
    witness = run_path(str(Path(__file__).with_name("26-verify-trapped-pivot.py")))["verify"]()
    trapped_check = check(witness["rounds"])
    assert not trapped_check["B_win_certified"]
    print(json.dumps({"mixed": {"wall_pairs": mixed, "checks": mixed_check},
                      "asymmetric": {"wall_pairs": asymmetric, "checks": asymmetric_check},
                      "trapped": trapped_check}, indent=2))


if __name__ == "__main__":
    main()
