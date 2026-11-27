"""Search and verify a small family of one-wall full-rule finishes at b7."""
from functools import lru_cache
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
POLICY = run_path(str(HERE / "86-verify-b7-policy.py"))
REF = POLICY["REF"]
CELL = POLICY["CELL"]
BOARD = REF["rules"]
MOVABLE = REF["movable"]
EDGE = BOARD["edge"]
NEIGHBORS = REF["NEIGHBORS"]
ACTIONS = POLICY["actions"]
REPLAY = POLICY["replay"]


def square(point):
    return chr(96 + point[0]) + str(point[1])


@lru_cache(maxsize=1024)
def wall_cuts(layout, required_edges):
    return tuple((slot, after) for slot, after in REF["wall_layouts"](layout)
                 if BOARD["EDGES"][slot] & required_edges)


def policy_check(position, route):
    """Accept a fixed ordinary route against an overestimate of B replies."""
    a, b, turn, reserves, layout = position
    assert turn == 1 and a == route[0]
    assert len(route) <= 4 and reserves[1] > 0
    base = REF["closed"](layout)
    required = frozenset(EDGE(p, q) for p, q in zip(route, route[1:]))
    assert required.isdisjoint(base)
    possible_b = {b}
    wall_checks = pawn_checks = 0
    for ply, (point, target) in enumerate(zip(route, route[1:])):
        assert target in NEIGHBORS[point]
        next_pawns = set(possible_b)  # Include every safe wall turn as a stay.
        relevant = frozenset(EDGE(p, q) for p, q in zip(route[ply:], route[ply + 1:]))
        for defender in possible_b:
            if defender == point or defender in NEIGHBORS[point]:
                return None
            for _, new_layout in wall_cuts(layout, relevant):
                wall_checks += 1
                if (point in REF["goal_component"](new_layout, 9)
                        and defender in REF["goal_component"](new_layout, 1)):
                    return None
            for dest in NEIGHBORS[defender]:
                if EDGE(defender, dest) in base:
                    continue
                pawn_checks += 1
                if dest[1] == 1 or dest == target:
                    return None
                next_pawns.add(dest)
        if target in next_pawns:
            return None
        possible_b = next_pawns
    assert route[-1][1] == 9
    return dict(wall_tests=wall_checks, pawn_steps=pawn_checks)


def routes(a, base, remaining):
    if a[1] == 9:
        yield (a,)
    elif remaining:
        for neighbor in NEIGHBORS[a]:
            if EDGE(a, neighbor) in base:
                continue
            for suffix in routes(neighbor, base, remaining - 1):
                if a not in suffix:
                    yield (a, *suffix)


def check_all():
    cases = json.loads((HERE / "86-roof-b7-exceptions-cases.json").read_text(encoding="utf-8-sig"))
    reports = []
    for case in cases:
        name = case["name"]
        if name.endswith(("-Vb7", "-Vb8")):
            continue
        position = REPLAY(case["history"])
        checked = []
        for repair, after_repair in ACTIONS(position).items():
            if repair[0] not in "HV":
                continue
            a, _, _, _, layout = after_repair
            for route in routes(a, REF["closed"](layout), 3):
                counts = policy_check(after_repair, route)
                if counts is not None:
                    checked.append({"first_A_wall": repair, "route": list(map(square, route)),
                                    "win_bound": 2 * len(route) - 1, **counts})
        reports.append({"case": name, "history": case["history"], "verified_policies": checked})
        print(name, checked)
    (HERE / "88-b7-short-fixed-repair-replay.json").write_text(
        json.dumps(reports, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    assert not sys.flags.optimize
    check_all()
