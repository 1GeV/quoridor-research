"""Check the two-reply theorem for every center-file gap."""
from pathlib import Path
from runpy import run_path
import hashlib
import json

HERE = Path(__file__).resolve().parent
rule = run_path(str(HERE / "12-verify-protected-path.py"))
SLOTS, EDGES, compatible, edge = (rule[n] for n in ("SLOTS", "EDGES", "compatible", "edge"))


def wall(label):
    assert len(label) == 3
    slot = label[0], ord(label[1]) - 96, int(label[2])
    assert slot in SLOTS
    return slot


FILE = {edge((5, y), (5, y + 1)) for y in range(1, 9)}
NEUTRAL = tuple(w for w in SLOTS if not EDGES[w] & FILE)
GEOMETRY = {w: set(v for v in SLOTS if compatible(w, (v,))) for w in SLOTS}


def bit(p):
    x, y = p
    return 1 << ((y - 1) * 9 + x - 1)


EAST = sum(bit((x, y)) for x in range(1, 9) for y in range(1, 10))
NORTH = (1 << 72) - 1
GOAL = sum(bit((x, 9)) for x in range(1, 10))
CUTS = {w: tuple(sum(bit(p) for p, q in EDGES[w] if p[axis] != q[axis])
                 for axis in (0, 1)) for w in SLOTS}


def route_to_north(layout):
    east, north = EAST, NORTH
    for w in layout:
        xcut, ycut = CUTS[w]
        east &= ~xcut
        north &= ~ycut
    reached = GOAL
    while True:
        expanded = reached | ((reached & east) << 1) | ((reached >> 1) & east)
        expanded |= ((reached & north) << 9) | ((reached >> 9) & north)
        if expanded == reached:
            return reached & NORTH
        reached = expanded


def verify_gap(record):
    gap = record["gap"]
    attacked_edge = edge((5, gap), (5, gap + 1))
    attacks = tuple(w for w in SLOTS if attacked_edge in EDGES[w])
    assert len(attacks) == 2
    eligible = tuple(w for w in SLOTS if w not in attacks)
    guards = tuple(w for w in NEUTRAL if any(w not in GEOMETRY[t] for t in attacks))
    assert len(guards) == 4
    rows = record["policy"]
    policy = {wall(row["firstA"]): wall(row["chosenFirstReply"]) for row in rows}
    assert len(rows) == len(policy) and set(policy) == set(eligible)

    first_layouts = second_layouts = second_pawn_cases = 0
    for first_a, first_b in policy.items():
        assert first_b in guards and first_b in GEOMETRY[first_a]
        first_pair = first_a, first_b
        assert route_to_north((first_a,)) & ~route_to_north(first_pair) == 0
        first_layouts += 1

        for second_a in eligible:
            if not all(second_a in GEOMETRY[w] for w in first_pair):
                continue
            layout = (*first_pair, second_a)
            wanted = route_to_north(layout)
            second_layouts += 1
            second_pawn_cases += wanted.bit_count()
            exposed = tuple(a for a in attacks if all(a in GEOMETRY[w] for w in layout))
            covered = 0
            for second_b in (guards if exposed else NEUTRAL):
                if all(second_b in GEOMETRY[w] for w in layout) and all(
                    second_b not in GEOMETRY[a] for a in exposed
                ):
                    covered |= route_to_north((*layout, second_b))
                    if wanted & ~covered == 0:
                        break
            assert wanted & ~covered == 0, (gap, layout)
    return {"gap": gap, "first_layouts": first_layouts, "second_layouts": second_layouts,
            "second_pawn_cases": second_pawn_cases}


def main():
    raw = (HERE / "35-guard-single-gap-diagnostic.json").read_bytes()
    records = [entry for entry in json.loads(raw) if entry["neutralOnly"] is False]
    assert [entry["gap"] for entry in records] == list(range(1, 9))
    verified = [verify_gap(entry) for entry in records]
    print(json.dumps({"verified": verified, "totals": {
        column: sum(row[column] for row in verified)
        for column in ("first_layouts", "second_layouts", "second_pawn_cases")
    }, "certificate_sha256": hashlib.sha256(raw).hexdigest()}, indent=2))


if __name__ == "__main__":
    main()
