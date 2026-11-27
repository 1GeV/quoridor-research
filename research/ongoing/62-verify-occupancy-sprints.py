"""Generate and check restricted continuations for the six slow roof replies."""

from collections import deque
from functools import cache
from itertools import combinations
import json
from pathlib import Path
from runpy import run_path

S61 = run_path(str(Path(__file__).with_name("61-verify-upper-ranks.py")))
S56, RULES, cells = (S61[k] for k in ("S56", "RULES", "cells"))
edge, neighbors = RULES["edge"], RULES["NEIGHBORS"]
deleted, movable, describe = (S56[k] for k in ("deleted", "movable", "describe"))
candidates = (("H", 6, 2), ("H", 8, 2), ("H", 1, 1),
              ("H", 3, 1), ("H", 5, 1), ("H", 7, 1))
exceptions = {("H", 1, 8), ("H", 2, 8), *(("V", x, 7) for x in range(3, 7))}


def from_goal(graph, goal_row):
    distance = {p: 0 for p in graph if p[1] == goal_row}
    pending = deque(distance)
    while pending:
        p = pending.popleft()
        for q in graph[p]:
            if q not in distance:
                distance[q] = distance[p] + 1
                pending.append(q)
    return distance


class Sprint:
    def __init__(self, closed, floor):
        self.closed = closed
        self.upper = {p for p in cells if p[1] >= floor}
        self.ordinary = {p: {q for q in neighbors[p] if edge(p, q) not in closed}
                         for p in cells}
        fast_b = {b: set(replies) for b, replies in self.ordinary.items()}
        fast_a = {a: ordinary & self.upper for a, ordinary in self.ordinary.items()
                  if a in self.upper}
        for middle in cells:
            for p, q in combinations(self.ordinary[middle], 2):
                if middle in self.upper:
                    fast_b[p].add(q)
                    fast_b[q].add(p)
                    if p in self.upper and q in self.upper:
                        fast_a[p].add(q)
                        fast_a[q].add(p)
        self.safe_time = from_goal(fast_b, 1)
        self.optimistic_a = from_goal(fast_a, 9)
        self.rank = self.make_rank()

    def replies(self, b, a):
        result = {b, *(self.ordinary[b] - {a})}
        if a in self.ordinary[b]:
            result.update(self.ordinary[a] - {b})
        return result

    def a_moves(self, a, b):
        return sorted(self.upper.intersection(movable(a, b, self.closed)),
                      key=lambda p: (self.optimistic_a.get(p, 82), p))

    def make_rank(self):
        @cache
        def decision(a, b, turns):
            if self.optimistic_a.get(a, 82) > turns or b[1] == 1:
                return None
            for p in self.a_moves(a, b):
                if p[1] == 9:
                    return p
                if turns > 1 and all(decision(p, q, turns - 1) is not None
                                     for q in sorted(self.replies(b, p))):
                    return p
            return None
        return decision

    def plan(self, a, b, *, use_race_bound=True):
        high = min(self.safe_time.get(b, 82), 9) if use_race_bound else 9
        for turns in range(self.optimistic_a.get(a, 82), high + 1):
            if self.rank(a, b, turns) is not None:
                return turns
        return None


def solve(a, start_b, initial, floor, candidates, *, use_race_bound=True, check_augmentation=None):
    if check_augmentation is None:
        check_augmentation = S61["augmented_routes"]
    assert check_augmentation(initial, candidates, a)
    weights = {wall: 1 << i for i, wall in enumerate(candidates)}

    @cache
    def layout(mask):
        return (*initial, *(w for w in candidates if mask & weights[w]))

    @cache
    def sprint(mask):
        return Sprint(deleted(layout(mask)), floor)

    @cache
    def decision(b, mask):
        turns = sprint(mask).plan(a, b, use_race_bound=use_race_bound)
        if turns is not None:
            return ("sprint", turns)
        if a[1] - b[1] < 2:
            return None
        for wall in candidates:
            if mask & weights[wall]:
                continue
            mask_next = mask | weights[wall]
            proof = sprint(mask_next)
            if all(p[1] > 1 and decision(p, mask_next) is not None
                   for p in sorted({b, *proof.ordinary[b]})):
                return ("wall", wall)
        return None

    if decision(start_b, 0) is None:
        return None

    preparation = {}
    sprint_entries = set()
    prep_stack = [(0, start_b)]
    worst_finish = 0
    while prep_stack:
        mask, b = prep_stack.pop()
        if (mask, b) in preparation or (mask, b) in sprint_entries:
            continue
        kind, value = decision(b, mask)
        if kind == "sprint":
            sprint_entries.add((mask, b))
            worst_finish = max(worst_finish, mask.bit_count() + value)
            continue
        preparation[mask, b] = value
        assert S56["can_place"](value, layout(mask), (a, b))
        assert a[1] - b[1] >= 2
        new_mask = mask | weights[value]
        prep_stack.extend((new_mask, p) for p in {b, *sprint(new_mask).ordinary[b]})
    sprint_nodes = {}
    sprint_stack = [(mask, a, b, decision(b, mask)[1]) for mask, b in sprint_entries]
    while sprint_stack:
        mask, p, b, n = sprint_stack.pop()
        if (mask, p, b, n) in sprint_nodes:
            continue
        model = sprint(mask)
        q = model.rank(p, b, n)
        assert q is not None and q in model.a_moves(p, b)
        assert b[1] > 1
        sprint_nodes[mask, p, b, n] = q
        if q[1] != 9:
            assert n > 1
            for reply in model.replies(b, q):
                assert reply[1] > 1
                sprint_stack.append((mask, q, reply, n - 1))
    return {
        "floor": floor,
        "max_preparation_turns": max(mask.bit_count() for mask, _ in sprint_entries),
        "max_sprint_turns": max(decision(b, mask)[1] for mask, b in sprint_entries),
        "max_total_A_turns": worst_finish,
        "sprint_enters": [[mask, describe(b), decision(b, mask)[1]]
                          for mask, b in sorted(sprint_entries)],
        "preparation": [[mask, describe(b), w]
                        for (mask, b), w in sorted(preparation.items())],
        "sprint": [[mask, describe(p), describe(b), n, describe(q)]
                   for (mask, p, b, n), q in sorted(sprint_nodes.items())],
    }


def check():
    a, b, initial = S61["entry"]()
    output = []
    for wall in S61["upper_replies"](a, b, initial):
        if wall in exceptions:
            floor = 7 if wall[0] == "H" else 6
            plan_walls = ((*candidates[:2], ("V", 1, 3), ("H", 3, 6))
                          if wall == ("H", 1, 8) else candidates)
            result = solve(a, b, (*initial, wall), floor, plan_walls)
            assert result is not None
            assert result["max_total_A_turns"] == (10 if wall == ("H", 1, 8) else 14)
            output.append({"B_wall": wall, "candidate_walls": plan_walls, "result": result})
    assert len(output) == 6
    return {"results": output}


if __name__ == "__main__":
    print(json.dumps(check(), indent=2))
