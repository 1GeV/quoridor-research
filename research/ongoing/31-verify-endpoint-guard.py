"""Independently verify the e1–e2 protection policy with arbitrary rear cuts."""
from pathlib import Path
from runpy import run_path
import hashlib
import json

HERE = Path(__file__).resolve().parent
rule = run_path(str(HERE / "12-verify-protected-path.py"))
SLOTS, EDGES, NEIGHBORS, compatible, deleted, edge = (
    rule[n] for n in ("SLOTS", "EDGES", "NEIGHBORS", "compatible", "deleted", "edge")
)


def wall(label):
    assert len(label) == 3
    slot = label[0], ord(label[1]) - 96, int(label[2])
    assert slot in SLOTS
    return slot


ATTACKS = tuple(map(wall, ("Hd1", "He1")))
GUARDS = tuple(map(wall, ("Vd1", "Hc1", "Ve1", "Hf1")))
FILE = {edge((5, y), (5, y + 1)) for y in range(1, 9)}
ELIGIBLE = tuple(slot for slot in SLOTS if slot not in ATTACKS)
NEUTRAL = tuple(slot for slot in SLOTS if not EDGES[slot] & FILE)


def route_to_north(layout):
    closed = deleted(layout)
    frontier = [(x, 9) for x in range(1, 10)]
    visited = set(frontier)
    for p in frontier:
        for q in NEIGHBORS[p]:
            if q not in visited and edge(p, q) not in closed:
                visited.add(q)
                frontier.append(q)
    return {p for p in visited if p[1] != 9}


def both_protected(layout):
    return all(not compatible(w, layout) for w in ATTACKS)


def verify():
    source = (HERE / "31-endpoint-guard-check.json").read_bytes()
    rows = json.loads(source)["policy"]
    policy = {wall(row["firstA"]): wall(row["chosenFirstReply"]) for row in rows}
    assert len(rows) == len(policy) and set(policy) == set(ELIGIBLE)
    first_pawns = second_pawns = second_layouts = 0
    for first_a, first_b in policy.items():
        assert first_b in GUARDS and first_b in NEUTRAL and compatible(first_b, (first_a,))
        assert route_to_north((first_a,)) <= route_to_north((first_a, first_b))
        first_pawns += len(route_to_north((first_a,)))
        after_pair = first_a, first_b
        for second_a in ELIGIBLE:
            if not compatible(second_a, after_pair):
                continue
            before_reply = (*after_pair, second_a)
            valid_before = route_to_north(before_reply)
            second_layouts += 1
            second_pawns += len(valid_before)
            candidates = NEUTRAL if both_protected(before_reply) else GUARDS
            valid_covered = set()
            for second_b in candidates:
                assert second_b in NEUTRAL
                if compatible(second_b, before_reply) and both_protected((*before_reply, second_b)):
                    valid_covered |= route_to_north((*before_reply, second_b))
                    if valid_before <= valid_covered:
                        break
            assert valid_before <= valid_covered, (before_reply, valid_before - valid_covered)

    return {"first_slots": len(policy), "first_pawn_cases": first_pawns,
            "second_layouts": second_layouts, "second_pawn_cases": second_pawns,
            "policy_sha256": hashlib.sha256(source).hexdigest()}


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2))
