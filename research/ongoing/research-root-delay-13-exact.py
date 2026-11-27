"""Replay the shelved 13-turn candidates against explicit defender policies."""
from functools import lru_cache
from collections import deque
from pathlib import Path
from runpy import run_path
import argparse
import json
import sys

HERE = Path(__file__).resolve().parent
REF = run_path(str(HERE / "frontier-verify.py"))
COMPATIBLE, CLOSED, COMPONENT, MOVABLE, CELL, WALL, ORDER = (
    REF[k] for k in ("compatible", "closed", "goal_component", "movable",
                    "parse_cell", "parse_wall", "wall_index"))
BASE = CELL("e1"), CELL("e9")
GUARDS = WALL("Hd8"), WALL("He8")
SPECIAL = WALL("Hd2")
NEIGHBORS, EDGE = REF["NEIGHBORS"], REF["edge"]


@lru_cache(maxsize=8000)
def goal_distance(layout):
    blocked = CLOSED(layout)
    frontier = deque((file, 9) for file in range(1, 10))
    distance = dict.fromkeys(frontier, 0)
    while frontier:
        point = frontier.popleft()
        for entry in NEIGHBORS[point]:
            if entry not in distance and EDGE(point, entry) not in blocked:
                distance[entry] = distance[point] + 1
                frontier.append(entry)
    return distance


def wall_name(wall):
    return wall[0] + square(wall[1:])


def square(pawn):
    return chr(96 + pawn[0]) + str(pawn[1])


def add(layout, wall, a, b):
    if not COMPATIBLE(wall, layout):
        return None
    new_layout = tuple(sorted((*layout, wall), key=ORDER))
    if a in COMPONENT(new_layout, 9) and b in COMPONENT(new_layout, 1):
        return new_layout
    return None


def guard_or_walk(a, b, layout, guard):
    if guard is None:
        for g in GUARDS:
            if g in layout:
                guard = g
                break
            if (with_guard := add(layout, g, a, b)) is not None:
                return b, with_guard, g, wall_name(g)
        assert guard is not None
    left, right = (guard[1], 9), (guard[1] + 1, 9)
    assert b in (left, right)
    next_cell = right if b == left else left
    assert next_cell in MOVABLE(b, a, CLOSED(layout))
    return next_cell, layout, guard, square(next_cell)


def defend(a, b, layout, high, guard, turns, choice, last_gap=7):
    if guard is None and turns == 1 and a == (5, 2) and not layout:
        after = add(layout, SPECIAL, a, b)
        assert after is not None
        return b, after, max(high, 2), None, wall_name(SPECIAL)
    if guard is not None and 2 <= a[1] <= last_gap and high < a[1]:
        x, y = a
        starts = [c for c in (x - 1, x) if 1 <= c <= 8]
        if choice == "right" or (choice == "inside" and x <= 5) or (choice == "outside" and x > 5):
            starts.reverse()
        for col in starts:
            candidate = ("H", col, y)
            after = add(layout, candidate, a, b)
            if after is not None:
                return b, after, y, guard, wall_name(candidate)
    next_cell, after, new_guard, action = guard_or_walk(a, b, layout, guard)
    return next_cell, after, max(high, a[1]), new_guard, action


def attack(walls, first, choice, max_turns, last_gap=7, strong_prune=False):
    walls = tuple(map(WALL, walls))
    a, b = BASE
    if first:
        layout = ()
        guard = None
    else:
        b, layout, guard, act = guard_or_walk(a, b, (), None)
        assert act == "Hd8"
    expanded = 0

    @lru_cache(maxsize=25000)
    def search(a, b, layout, high, guard, remaining, turns):
        nonlocal expanded
        expanded += 1
        if 9 - a[1] + len(remaining) > max_turns - turns:
            return None
        if strong_prune:
            # Before the final step there are no jumps through B on row 9.
            # A final diagonal uses an open edge from the current square
            # onto row 9, so ordinary distance is a lower bound here.
            if goal_distance(layout).get(a, 82) + len(remaining) > max_turns - turns:
                return None
            if any(not COMPATIBLE(wall, layout) for wall in remaining):
                return None
        # Until reaching goal the opposing pawn stays on row 9.
        # All A moves before the winning move are ordinary.
        actions = []
        for pawn in sorted(MOVABLE(a, b, CLOSED(layout)), key=lambda q: (-q[1], abs(q[0] - 5), q)):
            if pawn[1] == 9:
                if not remaining:
                    return (square(pawn),)
                continue
            actions.append((square(pawn), pawn, layout, remaining))
        for wall in remaining:
            after = add(layout, wall, a, b)
            if after is not None:
                actions.append((wall_name(wall), a, after, tuple(w for w in remaining if w != wall)))
        for name, target, after, rest in actions:
            reply, new_layout, new_high, new_guard, reply_label = defend(
                target, b, after, high, guard, turns + 1, choice, last_gap)
            candidate = search(target, reply, new_layout, new_high, new_guard, rest, turns + 1)
            if candidate is not None:
                return name, reply_label, *candidate
        return None

    witness = search(a, b, layout, 1, guard, walls, 0)
    return witness, expanded


def main():
    assert not sys.flags.optimize
    parser = argparse.ArgumentParser()
    parser.add_argument("stocks", nargs="+", type=int)
    parser.add_argument("--choice", choices=("left", "right", "inside", "outside"), default="left")
    parser.add_argument("--fourteen", action="store_true")
    parser.add_argument("--limit", type=int)
    parser.add_argument("--strong-prune", action="store_true")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--attacker-order", choices=("both", "first", "second"), default="both")
    args = parser.parse_args()
    output = []
    for stock in args.stocks:
        turns = 14 if args.fourteen else 13
        last_gap = 8 if args.fourteen else 7
        source = json.loads((HERE / f"research-root-delay-{turns}-k{stock}.json").read_text("utf-8"))
        if args.fourteen:
            wall_sets = source["candidates"]
            assert source["survivors"] == len(wall_sets)
        else:
            wall_sets = [item["walls"] for item in source["examples"]]
            assert source["relaxed_witnesses"] == len(wall_sets), "Rerun with a larger sample limit."
        if args.limit is not None:
            wall_sets = wall_sets[:args.limit]
        orders = {"both": (True, False), "first": (True,), "second": (False,)}
        resolved = []
        expanded = 0
        for walls in wall_sets:
            for attacker_first in orders[args.attacker_order]:
                moves, visited = attack(walls, attacker_first, args.choice, turns, last_gap, args.strong_prune)
                expanded += visited
                if moves is not None:
                    resolved.append({"walls": walls, "attacker_first": attacker_first,
                                     "moves": moves})
        item = {"stock": stock, "wall_sets": len(wall_sets), "expanded": expanded,
                "valid_wins": resolved}
        output.append(item)
        print(stock, 'wall sets', item["wall_sets"], 'wins', len(resolved), 'expanded', expanded, flush=True)
    filename = f"research-root-delay-{turns}-exact-{args.choice}.json"
    if args.fourteen:
        filename = f"research-root-delay-14-exact-{args.choice}-{''.join(map(str, args.stocks))}.json"
    (args.output or HERE / filename).write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
