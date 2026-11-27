"""Check a bounded neutral guard game on files a through e."""
import argparse
from functools import lru_cache
import hashlib
import json
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
rules = run_path(str(HERE / "12-verify-protected-path.py"))
SLOTS, EDGES, compatible = (rules[name] for name in ("SLOTS", "EDGES", "compatible"))
HALF = tuple(w for w in SLOTS if w[1] <= (4 if w[0] == "V" else 3))
index = {w: i for i, w in enumerate(HALF)}
DUMMY = len(HALF)
EMPTY = (1 << 45) - 1
EAST = EMPTY ^ sum(1 << (4 + 5 * row) for row in range(9))
NORTH = (1 << 40) - 1
choices = tuple(range(len(HALF) + 1))
step_limit = 350000


def bit(p):
    x, y = p
    assert 1 <= x <= 5 and 1 <= y <= 9
    return 1 << (5 * (y - 1) + x - 1)


CUT = [tuple(sum(bit(p) for p, q in EDGES[w] if p[axis] != q[axis])
             for axis in (0, 1)) for w in HALF] + [(0, 0)]
CONFLICT = [sum(1 << i for i, other in enumerate(HALF) if not compatible(w, (other,)))
            for w in HALF] + [0]
PAIRS = [tuple((bit(p), bit(q)) for p, q in sorted(EDGES[w])) for w in HALF]


def delete(east, north, action):
    removed_x, removed_y = CUT[action]
    return east & ~removed_x, north & ~removed_y


def connects(start, target, east, north):
    reached = start
    while not reached & target:
        expanded = reached | ((reached & east) << 1) | ((reached >> 1) & east)
        expanded |= ((reached & north) << 5) | ((reached >> 5) & north)
        if expanded == reached:
            return False
        reached = expanded
    return True


def check(gaps):
    guards = tuple(tuple(index[w] for w in (("V", 4, r), ("H", 3, r))) for r in gaps)
    visited = 0
    failure = {}
    chosen = {}
    used = 0

    @lru_cache(maxsize=None)
    def all_responses(placed, exclusions, east, north, exposed):
        if not exposed:
            return True
        for action in choices:
            flag = 0 if action == DUMMY else (1 << action)
            if flag & exclusions:
                continue
            if not reply(placed, exclusions, east, north, exposed, action):
                failure[placed, exposed] = action
                return False
        return True

    def reply(placed, exclusions, east, north, exposed, action):
        nonlocal visited, used
        visited += 1
        if visited > step_limit:
            raise RuntimeError("Local check reached its prescribed node cap")
        flag = 0 if action == DUMMY else (1 << action)
        next_exclusions = exclusions | CONFLICT[action]
        next_east, next_north = delete(east, north, action)
        next_exposed = tuple(i for i in exposed if action not in guards[i])
        if not next_exposed:
            return True
        for i in next_exposed:
            if all(next_exclusions & (1 << g) for g in guards[i]):
                return False
        for i in next_exposed:
            for guard in guards[i]:
                if next_exclusions & (1 << guard):
                    continue
                after_east, after_north = delete(next_east, next_north, guard)
                if not all(connects(p, q, after_east, after_north) for p, q in PAIRS[guard]):
                    continue
                used += 1
                if all_responses(placed | flag | (1 << guard),
                                 next_exclusions | CONFLICT[guard],
                                 after_east, after_north, tuple(j for j in next_exposed if j != i)):
                    chosen[placed, exposed, action] = guard
                    return True
        return False

    solved = all_responses(0, 0, EAST, NORTH, tuple(range(len(gaps))))
    out = {"gaps": gaps, "success": solved, "A_actions_checked": visited,
           "component_preserving_replies_tried": used, "memoized_positions": all_responses.cache_info().currsize}
    if solved:
        # Traverse only the certificate reachable under the chosen B rule.
        reached = set()
        rows = []
        def emit(placed, exclusions, exposed):
            if (placed, exposed) in reached or not exposed:
                return
            reached.add((placed, exposed))
            for action in choices:
                flag = 0 if action == DUMMY else 1 << action
                if flag & exclusions:
                    continue
                next_exposed = tuple(i for i in exposed if action not in guards[i])
                if not next_exposed:
                    continue
                g = chosen[placed, exposed, action]
                rows.append([placed, list(exposed), action, g])
                emit(placed | flag | (1 << g), exclusions | CONFLICT[action] | CONFLICT[g],
                     tuple(i for i in next_exposed if g not in guards[i]))
        emit(0, 0, tuple(range(len(gaps))))
        out["certificate_rows"] = len(rows)
        return out, rows
    def label(i):
        if i == DUMMY:
            return "dummy"
        w = HALF[i]
        return w[0] + chr(96 + w[1]) + str(w[2])
    out["root_refuting_action"] = label(failure[0, tuple(range(len(gaps)))])
    return out, []


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("gaps", type=int, nargs="+")
    parser.add_argument("--certificate", action="store_true")
    args = parser.parse_args()
    gaps = tuple(args.gaps)
    assert 1 <= len(gaps) <= 3 and all(1 <= r <= 8 for r in gaps)
    assert all(a + 3 <= b for a, b in zip(gaps, gaps[1:]))
    out, rows = check(gaps)
    if rows and args.certificate:
        path = HERE / ("37-half-board-" + "-".join(map(str, gaps)) + "-certificate.json")
        data = (json.dumps({"gaps": gaps, "rows": rows}, separators=(",", ":")) + "\n").encode("utf-8")
        path.write_bytes(data)
        out["certificate_sha256"] = hashlib.sha256(data).hexdigest()
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
