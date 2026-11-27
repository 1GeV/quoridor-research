"""Check short full-rule continuations after the two-wall e5 entrance cuts."""
from collections import Counter, deque
from functools import lru_cache
import json
from pathlib import Path
from runpy import run_path
import sys
from time import perf_counter

HERE = Path(__file__).resolve().parent
DIRECT = run_path(str(HERE / "186-verify-d6-e5-direct-frontier.py"))
ACTIONS, CELL, NAME, REPLAY, load, RULES, GRAPH = (
    DIRECT[key] for key in ("ACTIONS", "CELL", "NAME", "REPLAY", "load", "RULES", "GRAPH")
)
OUT = HERE / "187-d6-two-wall-entrance-repairs-check.json"
CAPS = (5, 9, 15, 23)
E5, B5 = map(CELL, ("e5", "b5"))


class BudgetExceeded(Exception):
    pass


def fixture_data():
    data = load(DIRECT["OUT"].name)
    ref = REPLAY(data["history"])
    witnesses = {}
    orders = Counter()
    first_menu = ACTIONS(ACTIONS(ref)["d6"])
    cached_menus = {}
    for order, history in data["second_ply_blockers"].items():
        first, second = order.split("/")
        if first[0] not in "HV" or second[0] not in "HV":
            continue
        key = "/".join(sorted((first, second)))
        assert history == data["history"] + ["d6", first, "e6", second]
        if first not in cached_menus:
            e6 = DIRECT["ordinary"](first_menu[first], "e6")
            assert e6 is not None
            cached_menus[first] = ACTIONS(e6)
        state = cached_menus[first][second]
        assert state[:4] == (CELL("e6"), CELL("g4"), 0, (3, 0))
        assert set(ref[4]) < set(state[4]) and len(state[4]) == len(ref[4]) + 2
        assert DIRECT["ordinary"](state, "e5") is None
        assert witnesses.setdefault(key, state) == state
        orders[key] += 1
    assert len(witnesses) == 138 and Counter(orders.values()) == {2: 136, 1: 2}
    assert {key for key, orders_count in orders.items() if orders_count == 1} == {
        "Hd5/Vd6", "He5/Vd6"}
    return data, witnesses


def reachable_rows(board, target):
    closed = RULES["closed"](board)
    distances = {target: 0}
    queue = deque(distances)
    while queue:
        point = queue.popleft()
        for neighbor in GRAPH["neighbors"](point, closed):
            if neighbor in distances:
                continue
            distances[neighbor] = 1 + distances[point]
            queue.append(neighbor)
    return distances


def bounded_rank(board, eligible, b5_layer, max_time=None):
    closed = RULES["closed"](board)
    distances = reachable_rows(board, E5)
    counter = Counter()

    @lru_cache(maxsize=25000)
    def verify(a, b, turn, remaining):
        counter["visits"] += 1
        if max_time is not None and (counter["visits"] > 20000 or
                                    counter["visits"] % 64 == 0 and perf_counter() > max_time):
            raise BudgetExceeded
        if a[1] == 9:
            return True
        if b[1] == 1:
            return False
        if turn == 1 and a == E5 and b in eligible:
            return True
        if turn == 0 and a == B5 and b in b5_layer:
            return True
        if not remaining:
            return False
        if turn == 0:
            candidates = sorted(RULES["movable"](a, b, closed),
                                key=lambda q: (q[1] != 9, distances.get(q, 81), q))
            return any(verify(q, b, 1, remaining - 1) for q in candidates)
        candidates = sorted(RULES["movable"](b, a, closed))
        assert candidates
        return all(verify(a, q, 0, remaining - 1) for q in candidates)

    return verify, counter


def main():
    assert sys.flags.optimize == 0
    problem, witnesses = fixture_data()
    region = load(DIRECT["REGION"]["OUT"].name)
    eligible = set(map(CELL, region["e5_B_start_region"]))
    b5_layer = set(map(CELL, region["b5_A_turn_superset"]))
    generate = len(sys.argv) > 1 and sys.argv[1] == "--generate"
    if generate:
        ranks = load(OUT.name)["ranks"] if OUT.exists() else {}
        targets = sys.argv[2:] or sorted(witnesses)
    else:
        assert not sys.argv[1:]
        saved = load(OUT.name)
        ranks = saved["ranks"]
        targets = sorted(ranks)

    visits = {}
    total_until = perf_counter() + 47
    for key in targets:
        if generate and (key in ranks or perf_counter() > total_until):
            continue
        state = witnesses[key]
        until = min(total_until, perf_counter() + 2) if generate else None
        verifier, counts = bounded_rank(state[4], eligible, b5_layer, until)
        if generate:
            try:
                for cap in CAPS:
                    if verifier(*state[:3], cap):
                        ranks[key] = cap
                        break
            except BudgetExceeded:
                pass
        else:
            assert ranks[key] in CAPS and verifier(*state[:3], ranks[key])
        visits[key] = counts["visits"]
    result = {"history": problem["history"], "ranks": ranks,
              "remaining_pairs": sorted(witnesses.keys() - ranks.keys()),
              "proved_layouts": len(ranks), "paired_layouts": len(witnesses),
              "upper_deadline": 48 + max(ranks.values(), default=0) + 28}
    if generate:
        OUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert saved == result
    print("Two-wall entrance layouts covered", len(ranks), "of", len(witnesses),
          "ranks", dict(Counter(ranks.values())), "visits in this run", sum(visits.values()))


if __name__ == "__main__":
    main()
