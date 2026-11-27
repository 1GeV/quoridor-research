"""Replay the H(h,3) branch against every subsequent strip-preserving wall."""
import argparse
from collections import Counter
import json
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
S69 = run_path(str(HERE / "69-verify-nonterminal-region.py"))
S61, S56, RULES, CHECK = (S69[k] for k in ("S61", "S56", "RULES", "CHECK"))
H, V = S69["H"], S69["V"]
upper_entries = S69["S67"]["slow_entries"]
cell, name = S56["cell"], S56["describe"]
deleted, can_place, movable = (S56[k] for k in ("deleted", "can_place", "movable"))
neighbors = CHECK["open_neighbors"]


def stays_below(wall, floor):
    return all(min(p[1], q[1]) < floor for p, q in RULES["EDGES"][wall])


def models(a, b, base, floor, counts):
    # A H(h,1) at half-turn 25, followed by the first exact B reply.
    start = (*base, H(8, 1))
    assert can_place(start[-1], base, (a, b))
    assert a[1] - b[1] >= 2
    pawn_replies = set(neighbors(b, deleted(start)))
    assert set(map(name, pawn_replies)) == {"c3", "d4", "e3"}
    direct = {V(7, 1), V(7, 2)}
    exceptional = H(1, 4)
    wall_replies = {w for w in RULES["SLOTS"]
                    if stays_below(w, floor) and can_place(w, start, (a, b))}
    assert direct | {exceptional} <= wall_replies
    counts["first_pawn_replies"] += len(pawn_replies)
    counts["first_wall_replies"] += len(wall_replies)

    # Distinct exact layouts share a sprint model when they differ only by
    # extra strip-preserving deletions. Check the A wall on each exact layout.
    common_wall = V(7, 1)
    asserts_common = wall_replies - direct - {exceptional}
    for w in sorted(asserts_common):
        assert can_place(common_wall, (*start, w), (a, b))
    east_pawn = cell("e3")
    assert can_place(common_wall, start, (a, east_pawn))
    counts["wall_replies_sharing_common_model"] += len(asserts_common)
    common = (*start, common_wall)
    common_closed = deleted(common)
    for q in (b, east_pawn):
        assert a[1] - q[1] >= 2
    common_b = {b, east_pawn, *neighbors(b, common_closed), *neighbors(east_pawn, common_closed)}

    fallback = (*start, exceptional, H(6, 1))
    assert can_place(fallback[-1], fallback[:-1], (a, b))
    fallback_b = {b, *neighbors(b, deleted(fallback))}

    return {
        "direct_pawns": (start, pawn_replies - {east_pawn}),
        "direct_Vg1": ((*start, V(7, 1)), {b}),
        "direct_Vg2": ((*start, V(7, 2)), {b}),
        "common_Vg1": (common, common_b),
        "after_Ha4": (fallback, fallback_b),
    }


def projected(b, a, closed):
    near = neighbors(b, closed)
    step_or_stay = {b} | (near - {a})
    return step_or_stay | (neighbors(a, closed) - {b} if a in near else set())


def generate(a, floor, layout, starts):
    cls = run_path(str(HERE / "62-verify-occupancy-sprints.py"))["Sprint"]
    model = cls(deleted(layout), floor)
    pending = [(a, b, 8) for b in starts]
    nodes = {}
    while pending:
        key = p, q, n = pending.pop()
        if key in nodes:
            continue
        choice = model.rank(p, q, n)
        assert choice is not None, key
        nodes[key] = choice
        if choice[1] != 9:
            pending.extend((choice, t, n - 1) for t in projected(q, choice, model.closed))
    return [[name(p), name(q), n, name(w)] for (p, q, n), w in sorted(nodes.items())]


def replay(a, floor, layout, starts, table):
    nodes = {(cell(p), cell(q), n): cell(w) for p, q, n, w in table}
    assert len(nodes) == len(table)
    closed = deleted(layout)
    seen = set()
    pending = [(a, b, 8) for b in starts]
    while pending:
        key = p, q, n = pending.pop()
        if key in seen:
            continue
        assert 1 <= n <= 8 and floor <= p[1] < 9 and q[1] > 1
        assert p != q
        seen.add(key)
        w = nodes[key]
        assert w[1] >= floor and w in set(movable(p, q, closed))
        if w[1] != 9:
            assert n > 1
            pending.extend((w, t, n - 1) for t in projected(q, w, closed))
    assert seen == nodes.keys()
    return len(seen)


def run(make_certificate):
    path = HERE / "71-east-approach-certificate.json"
    cert = [] if make_certificate else json.loads(path.read_text(encoding="utf-8-sig"))
    lookup = {tuple(row["entry"]): row["tables"] for row in cert}
    assert len(lookup) == len(cert)
    a, b, prefix = S61["entry"]()
    assert a == cell("g7") and b == cell("d3")
    assert set(upper_entries) <= set(S61["upper_replies"](a, b, prefix))
    counts = Counter()
    for entry in upper_entries:
        floor = 7 if entry[0] == "H" else 6
        layout = (*prefix, entry)
        for wall in (H(6, 2), V(8, 2), V(1, 3), H(8, 3)):
            assert can_place(wall, layout, (a, b))
            layout = (*layout, wall)
        specs = models(a, b, layout, floor, counts)
        if make_certificate:
            lookup[entry] = {label: generate(a, floor, l, cells)
                             for label, (l, cells) in specs.items()}
            cert.append({"entry": entry, "tables": lookup[entry]})
        assert lookup[entry].keys() == specs.keys()
        for label, (l, cells) in specs.items():
            counts["sprint_nodes"] += replay(a, floor, l, cells, lookup[entry][label])
            counts["models"] += 1
    assert lookup.keys() == set(upper_entries)
    assert counts["first_pawn_replies"] == 15
    assert counts["first_wall_replies"] == 266
    assert counts["wall_replies_sharing_common_model"] == 251
    if make_certificate:
        path.write_text(json.dumps(cert, separators=(",", ":")), encoding="utf-8")
    return {"entries": len(lookup), **counts, "win_by_half_turn": 43}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--generate", action="store_true")
    print(json.dumps(run(parser.parse_args().generate), indent=2))
