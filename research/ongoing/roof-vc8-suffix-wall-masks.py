"""Check six pass certificates and derive maximal single-wall suffix masks.

No search for a new pawn strategy. Verification checks explicit coordinates,
all defender pawn moves and passes, and exact positive/negative jump tests.
"""
from collections import Counter
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
F = run_path(str(HERE / "frontier-verify.py"))
R = F["rules"]
E = run_path(str(HERE / "frontier-adaptive-wall-envelope-verify.py"))
actions, cell, wall = F["actions"], F["parse_cell"], F["parse_wall"]
closed, moves, adjacency = F["closed"], F["movable"], R["NEIGHBORS"]
slots, edges = R["SLOTS"], R["EDGES"]
identity = lambda *xs: xs
square = lambda p: chr(96 + p[0]) + str(p[1])
wall_name = lambda w: w[0] + square(w[1:])
GOAL = (9, 1)


def replay(history):
    state = cell("e1"), cell("e9"), 0, (10, 10), ()
    for label in history:
        state = dict(actions(state, identity))[label]
        assert not isinstance(state, str)
    return state


def analyse(cert):
    start_a, start_b, turn, stock, layout = replay(cert["history"])
    root = start_a, start_b, 0
    assert turn == 0 and list(stock) == cert["actualReservesAfterPrefix"] == [4, 4]
    assert [square(start_a), square(start_b), "A"] == cert["position"]
    assert list(map(wall_name, layout)) == cert["fixedLayout"]
    allowed_slots = tuple(w for w in slots if R["compatible"](w, layout))
    blocked = closed(layout)
    extended = [blocked | edges[w] for w in allowed_slots]
    universe = (1 << len(allowed_slots)) - 1
    to_names = lambda mask: [wall_name(w) for i, w in enumerate(allowed_slots) if mask >> i & 1]
    table = {}
    for (a, b, owner), reserve, labels, rank, choice in cert["rows"]:
        assert labels == cert["fixedLayout"] and reserve == [0, 0]
        key = cell(a), cell(b), "AB".index(owner)
        assert key not in table and type(rank) is int and rank > 0
        table[key] = rank, choice
    assert table[root][0] == cert["rootRank"]
    child = {}
    local = {}
    picked = {}
    for pos, (rank, choice) in table.items():
        a, b, owner = pos
        assert a != b and a[1] != 9 and b[1] != 1
        p, q = (a, b) if owner == 0 else (b, a)
        target = set(moves(p, q, blocked))
        assert target
        if owner == 0:
            actual = (min(t for t in target if t[1] == 9) if choice == "A-wins"
                      else cell(choice))
            assert actual in target and ((actual[1] == 9) == (choice == "A-wins"))
            picked[pos] = actual
            child[pos] = [] if actual[1] == 9 else [(actual, b, 1)]
            bad = [actual not in set(moves(a, b, new)) for new in extended]
        else:
            assert choice is None and all(t[1] != 1 for t in target)
            child[pos] = [(a, b, 0)] + [(a, t, 0) for t in sorted(target)]
            bad = [not set(moves(b, a, new)) <= target for new in extended]
        local[pos] = sum(1 << i for i, x in enumerate(bad) if x)
        assert all(z in table and table[z][0] < rank for z in child[pos])
    seen = set()
    todo = [root]
    while todo:
        pos = todo.pop()
        if pos not in seen:
            seen.add(pos)
            todo.extend(child[pos])
    assert seen == table.keys()
    suffix_bad = {}
    on_pass_gain = []
    legal_counts, counts_no_predecessor_walls = Counter(), Counter()
    legal_total = exact_total = 0
    one_move_slots = None
    exact_on_pass_intersection = universe
    for pos in sorted(table, key=lambda s: table[s][0]):
        unsafe = local[pos]
        for z in child[pos]:
            unsafe |= suffix_bad[z]
        suffix_bad[pos] = unsafe
        a, b, owner = pos
        if owner != 1:
            continue
        passed = (a, b, 0)
        safe = universe ^ suffix_bad[passed]
        exact_on_pass_intersection &= safe
        mask_legal = 0
        for label, _ in actions((a, b, 1, stock, layout), identity):
            if label[0] not in "HV":
                continue
            w = wall(label)
            mask_legal |= 1 << allowed_slots.index(w)
        legal = mask_legal.bit_count()
        checked = (mask_legal & safe).bit_count()
        # This counts real legal choices on the base board, not all arbitrary
        # compatible templates. Earlier hidden walls can remove legal options.
        legal_counts[checked] += 1
        legal_total += legal
        exact_total += checked
        counts_no_predecessor_walls[(mask_legal & ~safe).bit_count()] += 1
        on_pass_gain.append({"state": [square(a), square(b), "B"], "rank": table[pos][0],
                             "hidden_compatible": to_names(safe),
                             "hidden_legal_on_base": to_names(safe & mask_legal)})
        if pos == child[root][0]:
            assert one_move_slots is None
            one_move_slots = {"first_A_destination": square(picked[root]), "legal": legal,
                              "hidden_legal": checked, "visible_legal": legal - checked,
                              "visible_labels": to_names(mask_legal & ~safe)}
    assert one_move_slots is not None
    envelope = E["envelope"](layout, start_a, start_b, turn, table[root][0])
    envelope_hidden = [w for w in allowed_slots if edges[w].isdisjoint(envelope)]
    uniform = to_names(exact_on_pass_intersection)
    assert set(map(wall_name, envelope_hidden)) <= set(uniform)
    return {"case": cert["name"], "exact_history": cert["history"],
            "root_rank": table[root][0], "checked_states": len(table),
            "B_nodes": len(on_pass_gain), "root_envelope_hidden": len(envelope_hidden),
            "uniform_hidden": len(uniform), "uniform_hidden_labels": uniform,
            "after_first_A_move": one_move_slots,
            "B_node_wall_pairs_legal_on_base": legal_total,
            "B_node_wall_pairs_safe_on_base": exact_total,
            "hidden_reply_count_histogram": dict(sorted(legal_counts.items())),
            "visible_reply_count_histogram": dict(sorted(counts_no_predecessor_walls.items())),
            "nodes": on_pass_gain}


if __name__ == "__main__":
    assert not sys.flags.optimize
    source = json.loads((HERE / "roof-vc8-hidden-wall-pass-certificates.json").read_text(encoding="utf-8-sig"))
    reports = [analyse(c) for c in source["results"]]
    (HERE / "roof-vc8-suffix-wall-masks.json").write_text(json.dumps(reports, separators=(",", ":")) + "\n",
                                                       encoding="utf-8")
    print(json.dumps([{k: v for k, v in report.items() if k not in
                       ("nodes", "exact_history", "uniform_hidden_labels", "hidden_reply_count_histogram",
                        "visible_reply_count_histogram")} for report in reports], indent=2))

