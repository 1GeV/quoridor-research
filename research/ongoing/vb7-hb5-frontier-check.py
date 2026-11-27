"""Full c7 two-wall frontier, fixed Hb5 policy. Print the compact certificate as JSON."""
import json
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
V = run_path(str(HERE / "vb7-hb5-family-check.py"))
F = V["F"]
cell, wall, layout = V["cell"], V["wall"], V["layout"]
compatible, component, closed = V["compatible"], V["component"], V["closed"]
edge, edges = V["edge"], V["edges"]
A, B = cell("c7"), cell("h4")
PREP = "Hb5"
ARCHIVE = "frontier-vb7-c7-two-wall-0-3711-projected-check.json"


def frontier():
    data = json.loads((HERE / ARCHIVE).read_text("utf-8"))
    assert data["total_groups"] == 3711 and data["span"] == [0, 3711]
    history = data["history"]
    assert history[-4:] == ["Vb7", "c8", "Hb8", "Vc7"]
    V["check_entry"](history, ())  # Replay the common prefix only.
    base = {action for action in history if len(action) == 3}
    initial_screen = [row["paired_placements"] for row in data["verified"]]
    pairs = set()
    for orders in initial_screen + data["uncovered"]:
        (x, y), reverse = orders
        assert x != y and reverse == [y, x]
        pair = tuple(sorted((x, y)))
        assert pair not in pairs
        pairs.add(pair)
    assert len(pairs) == 3711
    # Check each intermediate position once, and the final concrete board
    # once per pair. Sharing the final board does not assume order legality.
    c8 = cell("c8")
    for x in {name for pair in pairs for name in pair}:
        assert compatible(wall(x), layout(base))
        mid = layout(base | {x})
        assert c8 in component(mid, 9) and B in component(mid, 1)
        assert A in F["movable"](c8, B, closed(mid))
    for x, y in pairs:
        assert compatible(wall(y), layout({x})) and compatible(wall(x), layout({y}))
        assert V["placements"](base | {x, y}, A, B)
    prior = {tuple(sorted(orders[0])) for orders in initial_screen}
    return base, sorted(pairs), prior


@dataclass
class Reply:
    name: str
    pawn: bool
    start: tuple
    before: set
    after: set
    guard: str | None
    trail: set
    goal_path: set
    conflicts: set


def common_proof(prep, slots):
    reference = layout(prep)
    pawns = sorted(chr(96+x) + str(y) for x, y in F["movable"](B, A, closed(reference)))
    assert pawns == ["g4", "h3", "h5", "i4"]
    ranks = {}
    special = V["SPECIAL"]
    for name in ["ordinary_wall", *pawns, *special]:
        guard, path = special.get(name, V["DEFAULT"])
        model = prep | ({name} if name in special else set()) | ({guard} if guard else set())
        steps = V["certify_route"](layout(model), tuple(map(cell, path.split())),
                                   cell(name) if name in pawns else B, bool(guard))
        ranks[name] = 2 + 2 * steps - 1 + 2 * bool(guard)
    walls = sorted(V["label"](slot) for slot, board in F["wall_layouts"](reference)
                   if A in component(board, 9) and B in component(board, 1))
    replies = []
    for name in pawns + walls:
        pawn = name in pawns
        start = cell(name) if pawn else B
        before = prep if pawn else prep | {name}
        guard, path = special.get(name, V["DEFAULT"])
        after = before | ({guard} if guard else set())
        points = list(map(cell, path.split()))
        trail = {edge(u, v) for u, v in zip(points, points[1:])}
        assert trail.isdisjoint(closed(layout(after)))
        assert not guard or compatible(wall(guard), layout(before))
        goal_path = V["one_path"](layout(after), start, 1)
        assert goal_path is not None
        conflicts = set() if pawn else {w for w in slots if not compatible(wall(name), layout({w}))}
        replies.append(Reply(name, pawn, start, before, after, guard, trail, goal_path, conflicts))
    return replies, ranks


def first_failure(pair, prep, replies, prep_conflicts, guard_conflicts):
    earlier = set(pair)
    if PREP in earlier:
        return "Hb5 already placed", PREP
    if earlier & prep_conflicts:
        return "Hb5 placement conflict", PREP
    if not V["placements"](prep | earlier, A, B):
        return "Hb5 fails route legality", PREP
    cuts = edges[wall(pair[0])] | edges[wall(pair[1])]
    for reply in replies:
        if earlier & reply.conflicts or (reply.pawn and edge(B, reply.start) in cuts):
            continue
        if not reply.trail.isdisjoint(cuts):
            reason = "route edge blocked"
        elif reply.guard and reply.guard not in earlier:
            if earlier & guard_conflicts[reply.guard]:
                reason = "guard placement conflict"
            elif (not reply.goal_path.isdisjoint(cuts) and
                  reply.start not in component(layout(reply.after | earlier), 1)):
                reason = "guard disconnects B"
            else:
                continue
        else:
            continue
        # If the prefix problem occurs only after an impossible B reply,
        # the row imposes no obligation on this pair.
        if reply.pawn or V["placements"](reply.before | earlier, A, B):
            return reason, reply.name
    return None


def main():
    if sys.flags.optimize:
        raise SystemExit("Run without -O for proof checks.")
    base, pairs, prior = frontier()
    prep = base | {PREP}
    slots = {w for pair in pairs for w in pair}
    conflicts = {g: {w for w in slots if not compatible(wall(g), layout({w}))}
                 for g in (PREP, "Va7", "Vc5")}
    replies, ranks = common_proof(prep, slots)
    certified = set()
    count = Counter()
    examples = {}
    for pair in pairs:
        failure = first_failure(pair, prep, replies, conflicts[PREP], conflicts)
        if failure:
            reason, reply = failure
            count[reason] += 1
            examples.setdefault(reason, {"pair": pair, "action": reply})
        else:
            certified.add(pair)
    # Compare only within the earlier 76-position Vg3 cohort.
    old, _ = V["read_witnesses"]()
    saved = json.loads((HERE / "vb7-hb5-family-result.json").read_text("utf-8"))
    assert {w for w in old if tuple(sorted(("Vg3", w))) in certified} == set(saved["covered"])
    assert len(certified) + count.total() == len(pairs)
    groups = defaultdict(list)
    for x, y in sorted(certified):
        groups[x].append(y)
    print(json.dumps({
        "archive": ARCHIVE,
        "state": {"A": "c7", "B": "h4", "turn": "A", "stock_AB": [4, 3],
                  "fixed_walls": sorted(base)},
        "group_key": "Each key x with listed partner y adds the unordered pair {x,y} to fixed_walls.",
        "total_groups": len(pairs), "certified_groups": len(certified),
        "certified_ordered_histories": 2 * len(certified),
        "overlap_with_archive_verified": len(certified & prior),
        "addition_to_archive_verified": len(certified - prior),
        "union_with_archive_verified": len(certified | prior),
        "reference_reply_labels": len(replies), "reference_rank_from_A": ranks,
        "first_failure_counts": dict(sorted(count.items())),
        "first_failure_examples": examples, "certified_partners": dict(groups)
    }, separators=(",", ":")))


if __name__ == "__main__":
    main()

