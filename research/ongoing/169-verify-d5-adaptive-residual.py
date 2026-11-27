"""Find additional full-rule policies and replay them on the exact frontier."""
from collections import Counter
from functools import lru_cache
import json
from pathlib import Path
from runpy import run_path
import sys
from time import perf_counter

HERE = Path(__file__).resolve().parent
PREVIOUS = run_path(str(HERE / "168-verify-d5-exact-residual.py"))
load, CELL, NAME, RULES, ACTIONS, GRAPH = (
    PREVIOUS[key] for key in ("load", "CELL", "NAME", "RULES", "ACTIONS", "GRAPH")
)
MASK, goal_component, cuts, geometry, Discovery, BudgetReached = (
    PREVIOUS[key] for key in ("MASK", "goal_component", "cuts", "geometry", "Discovery", "BudgetReached")
)
SLOT_MASK, overlay, wall_mask = (PREVIOUS[key] for key in ("SLOT_MASK", "overlay", "wall_mask"))
OUT = HERE / "169-d5-adaptive-residual-check.json"
PRIORITY = ("Va7", "Vd3", "Vc4", "Ha7", "c6", "b5", "Ha8", "Vb8", "Hb7", "Hb8",
            "Va8", "c4", "Vd4", "Vb7", "Vb6", "Vb3", "c7", "b6", "c5", "b4", "c3")


@lru_cache(maxsize=1024)
def wall_candidates(board):
    deleted = wall_mask(RULES["closed"](board))
    entries = {}
    for (orientation, x, y), changed in RULES["wall_layouts"](board):
        label = orientation + NAME((x, y))
        edges = overlay(deleted, SLOT_MASK[label])
        entries[label] = (changed, goal_component(edges, 9), goal_component(edges, 1))
    return entries


def fast_actions(state):
    a, b, turn, stocks, board = state
    active, opponent = (b, a) if turn else (a, b)
    result = {}
    for dest in RULES["movable"](active, opponent, RULES["closed"](board)):
        if dest[1] == (1 if turn else 9):
            label = "B-wins" if turn else "A-wins"
            result[label] = label
        elif turn:
            result[NAME(dest)] = (a, dest, 0, stocks, board)
        else:
            result[NAME(dest)] = (dest, b, 1, stocks, board)
    if stocks[turn]:
        used = (stocks[0], stocks[1] - 1) if turn else (stocks[0] - 1, stocks[1])
        for label, (child, a_goals, b_goals) in wall_candidates(board).items():
            if MASK[a] & a_goals and MASK[b] & b_goals:
                result[label] = (a, b, 1 - turn, used, child)
    return result


class Adaptive(Discovery):
    def __init__(self, seconds, route_nodes, branches):
        super().__init__(seconds, route_nodes, branches)
        self.leaves = {}
        self.dead = set()

    def leaf(self, state, cap=10):
        self.counts["positions"] += 1
        if self.counts["positions"] > self.branches or perf_counter() > self.until:
            raise BudgetReached
        if state in self.leaves:
            return self.leaves[state]
        a, b, turn, stocks, board = state
        assert not turn
        path = self.route(board, a, b, stocks[1], cap, False)
        if path is not None:
            plan = {"finish": [None, " ".join(map(NAME, path))]}
            self.leaves[state] = plan
            return plan
        if stocks[0]:
            candidates = wall_candidates(board)
            for wall in PREVIOUS["WALLS"]:
                entry = candidates.get(wall)
                if entry is None:
                    continue
                changed, a_goals, b_goals = entry
                if not (MASK[a] & a_goals and MASK[b] & b_goals):
                    continue
                path = self.route(changed, a, b, stocks[1], cap - 1, True)
                if path is not None:
                    plan = {"finish": [wall, " ".join(map(NAME, path))]}
                    self.leaves[state] = plan
                    return plan
        self.leaves[state] = None
        return None

    def cover(self, state, depth, width, root=False):
        leaf = self.leaf(state)
        if leaf is not None:
            return leaf
        if depth <= 0 or (state, depth, width) in self.dead:
            return None
        actions = fast_actions(state)
        if "A-wins" in actions:
            return {"action": "A-wins"}
        # Test promising preparations first and check pawn replies before walls.
        choices = tuple(dict.fromkeys(PRIORITY + tuple(sorted(actions))))
        shortlist = []
        for action in choices:
            if action not in actions:
                continue
            replies = fast_actions(actions[action])
            if "B-wins" in replies:
                continue
            proofs, unresolved = {}, []
            order = sorted(replies, key=lambda reply: (
                reply[0] in "HV", reply not in PRIORITY, reply))
            for reply in order:
                plan = self.leaf(replies[reply])
                if plan is not None:
                    proofs[reply] = plan
                else:
                    unresolved.append(reply)
                    if len(unresolved) > (width if depth > 1 else 0):
                        break
            else:
                if not unresolved:
                    return {"action": action, "replies": proofs}
                shortlist.append((len(unresolved), action, proofs, unresolved, replies))
                if len(unresolved) <= 2:
                    for reply in unresolved:
                        branch = self.cover(replies[reply], depth - 1, width)
                        if branch is None:
                            break
                        proofs[reply] = branch
                    else:
                        return {"action": action, "replies": proofs}
        if root:
            print("Direct-route holes", [(n, a, xs) for n, a, _, xs, _ in sorted(shortlist)[:5]], flush=True)
        for number, action, proofs, unresolved, replies in sorted(shortlist):
            if number <= 2:
                continue
            for reply in unresolved:
                plan = self.cover(replies[reply], depth - 1, width)
                if plan is None:
                    break
                proofs[reply] = plan
            else:
                return {"action": action, "replies": proofs}
        self.dead.add((state, depth, width))
        return None


def main():
    assert sys.flags.optimize == 0
    _, states, histories, first_replies = PREVIOUS["fixtures"]()
    previous = load(PREVIOUS["OUT"].name)
    states = {key: states[key] for key in previous["remaining_pairs"]}
    generate = len(sys.argv) > 1 and sys.argv[1] == "--generate"
    if generate:
        results = load(OUT.name)["proofs"] if OUT.exists() else {}
        targets = sys.argv[2:] or list(states)
        total_time = perf_counter() + 90
        for key in targets:
            if key in results:
                continue
            seconds = min(9, total_time - perf_counter())
            if seconds <= 0:
                break
            budget = Adaptive(seconds, 450000, 33000)
            try:
                assert fast_actions(states[key]) == ACTIONS(states[key])
                plan = budget.cover(states[key], 2, 12, root=True)
            except BudgetReached:
                plan = None
            if plan is None:
                print("Open", key, budget.counts, flush=True)
                continue
            deadline = 44 + PREVIOUS["check"](states[key], plan, Counter())
            results[key] = {"history": histories[key], "deadline": deadline, "policy": plan}
            print("Solved", key, plan.get("action", plan.get("finish")), deadline, flush=True)
    else:
        assert not sys.argv[1:]
        saved = load(OUT.name)
        results = saved["proofs"]
    counts = Counter()
    for key, record in sorted(results.items()):
        assert record["history"] == histories[key] and PREVIOUS["REPLAY"](record["history"]) == states[key]
        assert record["deadline"] == 44 + PREVIOUS["check"](states[key], record["policy"], counts)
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
    print("Certified", len(results), "additional pairs.", len(remaining), "open.",
          result["fully_covered_first_actions"], "of 95 first actions covered.", dict(counts))


if __name__ == "__main__":
    main()
