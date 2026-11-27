"""Census of verified continuations through the first two B turns after Vc7."""

from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
NEIGHBORS = run_path(str(HERE / "frontier-vb7-c6-pawn-neighbors.py"))
LEGAL = NEIGHBORS["LEGAL"]
REPLAY = NEIGHBORS["REPLAY"]


def read(name, default=None):
    path = HERE / name
    return json.loads(path.read_text("utf-8")) if path.exists() else default


def main():
    assert not sys.flags.optimize
    funnel = read("frontier-vb7-c8-funnel.json")
    base = funnel["history"]
    first_replies = LEGAL(REPLAY(base))
    after_c7 = {move: LEGAL(child)["c7"] for move, child in first_replies.items()}
    full_reply_sets = {move: LEGAL(board) for move, board in after_c7.items()}
    expected_pairs = {(first, second) for first, replies in full_reply_sets.items()
                      for second in replies}
    assert len(first_replies) == 92 and len(expected_pairs) == 8132
    index = {}

    def add(first, second, bound_from_a, source):
        pair = (first, second)
        assert pair in expected_pairs and isinstance(bound_from_a, int) and bound_from_a > 0
        old = index.get(pair)
        if old is None or old["bound_from_A"] > bound_from_a:
            index[pair] = {"bound_from_A": bound_from_a, "source": source}

    def reverse_wall_and_pawn(first, second, bound_from_a, source):
        if (second, first) in expected_pairs:
            assert full_reply_sets[first][second] == full_reply_sets[second][first]
            add(second, first, bound_from_a, source)

    parent = read("frontier-vb7-c7-g4-parent-check.json")
    assert parent["parent"] == [*base, "g4", "c7"]
    assert parent["all_replies"] == len(full_reply_sets["g4"])
    for reply, strategy in parent["proof_by_reply"].items():
        bound = strategy["bound_after_reply"]
        add("g4", reply, bound, "g4 parent")
        if len(reply) == 3:
            reverse_wall_and_pawn("g4", reply, bound, "wall–g4 transposition")

    early = read("frontier-vb7-c7-early-vb5-complete-check.json")
    if early:
        assert early["history"] == [*base, "g4", "c7", "Vb5"]
        assert early["winner"] == "A" and early["proved_parent_replies"] == 92
        bound = early["half_turn_bound_from_A_turn"]
        add("g4", "Vb5", bound, "early Vb5 replay")
        reverse_wall_and_pawn("g4", "Vb5", bound, "wall–g4 transposition")

    two_pawn = read("frontier-vb7-c6-two-pawn-family-check.json")
    assert two_pawn["root_history"] == base
    assert {tuple(row["B_pawn_moves"]) for row in two_pawn["details"]} == {
        (p, q) for p, q in expected_pairs if len(p) == len(q) == 2}
    for row in two_pawn["details"]:
        add(*row["B_pawn_moves"], 1 + row["bound_from_c6"], "two pawn replies")

    source_names = [
        "frontier-vb7-c6-h5-wall-neighbors-0-12.json",
        "frontier-vb7-c6-neighbor-repairs-h5-check.json",
        "frontier-vb7-c6-neighbor-repairs-wall-first-check.json",
    ]
    for source_name in source_names:
        for row in read(source_name, []):
            first, second = row["history"][-4::2]
            assert row["history"] == [*base, first, "c7", second, "c6"]
            summary = row["summary"]
            if summary["uncovered"]:
                continue
            a_turn = full_reply_sets[first][second]
            assert LEGAL(a_turn)["c6"] == REPLAY(row["history"])
            assert summary["known"] == summary["total"] == len(LEGAL(LEGAL(a_turn)["c6"]))
            bound = 1 + summary["half_turn_bound"]
            add(first, second, bound, source_name)
            reverse_wall_and_pawn(first, second, bound, source_name)

    for pattern in ("frontier-vb7-c7-mixed-*-check.json",
                    "frontier-vb7-c7-two-wall-*-check.json"):
        for file in sorted(HERE.glob(pattern)):
            report = read(file.name)
            assert report["history"] == base
            for row in report["verified"]:
                pair = row["paired_placements"]
                representative = full_reply_sets[pair[0][0]][pair[0][1]]
                for first, second in pair:
                    assert full_reply_sets[first][second] == representative
                    add(first, second, row["verification"][0], file.name)

    shared_name = "vb7-hb5-frontier-result.json"
    shared = read(shared_name)
    if shared:
        board = shared["state"]
        assert (board["A"], board["B"], board["turn"], board["stock_AB"]) == ("c7", "h4", "A", [4, 3])
        assert set(board["fixed_walls"]) == {action for action in base if len(action) == 3}
        all_proven = [(first, second) for first, partners in shared["certified_partners"].items()
                      for second in partners]
        assert len(set(all_proven)) == len(all_proven) == shared["certified_groups"]
        bound = max(shared["reference_rank_from_A"].values())
        for first, second in all_proven:
            assert first < second and len(first) == len(second) == 3
            assert full_reply_sets[first][second] == full_reply_sets[second][first]
            add(first, second, bound, shared_name)
            add(second, first, bound, shared_name)

    ha5_path = "vb7-vc34-ha5-result.json"
    ha5 = read(ha5_path)
    if ha5:
        assert ha5["history"] == base
        for wall, entry in ha5["groups"].items():
            assert wall in ("Vc3", "Vc4")
            for bound, partners in entry["certified_partners_by_bound"].items():
                for partner in partners:
                    assert full_reply_sets[wall][partner] == full_reply_sets[partner][wall]
                    add(wall, partner, int(bound), ha5_path)
                    add(partner, wall, int(bound), ha5_path)

    family_path = "slice-c7-vb5-h4-family-certificate.json.proof-summary-native-verification.json"
    family = read(family_path)
    if family:
        assert family["winner"] == "A" and family["certified_stock"] == [0, 4]
        assert family["family_entry_history"] == [*base, "Vb5", "c7", "h3", "Vc5"]
        bound = 1 + family["half_turn_bound"]
        assert family["starting_positions"] == len(family["seed_walls"])
        for partner in family["seed_walls"]:
            state = full_reply_sets["Vb5"][partner]
            assert state == full_reply_sets[partner]["Vb5"]
            assert "Vc5" in LEGAL(state)
            add("Vb5", partner, bound, family_path)
            add(partner, "Vb5", bound, family_path)

    repair_summary = "slice-c7-va6-va8-prep-Vc5.json.proof-summary"
    native_repair = read(repair_summary + "-native-verification.json")
    python_repair = read(repair_summary + "-verification.json")
    if native_repair and python_repair:
        assert native_repair == python_repair
    repair = native_repair or python_repair
    if repair:
        summary, = read(repair_summary + ".json")
        assert summary["history"] == [*base, "Va6", "c7", "Va8", "Vc5"]
        assert repair["winner"] == "A" and repair["root_position"] == ["c7", "h4", "B"]
        assert repair["real_stock"] == [3, 3] and repair["certified_stock"] == [0, 3]
        assert repair["full_rule_states"] == summary["certificate"]["rows"]
        assert repair["layout_groups"] == summary["certificate"]["groups"]
        assert repair["terminal_edges"] == summary["certificate"]["terminalEdges"]
        from_first = full_reply_sets["Va6"]["Va8"]
        from_second = full_reply_sets["Va8"]["Va6"]
        assert from_first == from_second
        assert LEGAL(from_first)["Vc5"] == REPLAY(summary["history"])
        bound = 1 + repair["half_turn_bound"]
        add("Va6", "Va8", bound, repair_summary)
        add("Va8", "Va6", bound, repair_summary)

    types = {key: Counter() for key in ("pawn then pawn", "pawn then wall",
                                       "wall then pawn", "wall then wall")}
    by_first = {reply: {"total": len(children), "verified": 0, "unresolved": []}
                for reply, children in full_reply_sets.items()}
    for first, second in expected_pairs:
        category = " then ".join("pawn" if len(move) == 2 else "wall" for move in (first, second))
        types[category]["total"] += 1
        if (first, second) in index:
            types[category]["verified"] += 1
            by_first[first]["verified"] += 1
        else:
            by_first[first]["unresolved"].append(second)
    for item in by_first.values():
        item["unresolved"].sort()
    assert sum(row["verified"] for row in by_first.values()) == len(index)
    output = {"history": base, "verified_pairs": len(index), "all_pairs": len(expected_pairs),
              "complete_first_replies": [move for move, row in by_first.items() if not row["unresolved"]],
              "max_half_turns_from_after_Vc7_among_verified": 3 + max(
                  row["bound_from_A"] for row in index.values()),
              "by_move_type": {category: {key: counts[key] for key in ("total", "verified")}
                               for category, counts in types.items()},
              "by_first": by_first,
              "proofs": {first + "/" + second: index[first, second] for first, second in sorted(index)}}
    target = HERE / "frontier-vb7-c7-pair-census.json"
    temp = target.with_suffix(".tmp")
    temp.write_text(json.dumps(output, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    temp.replace(target)
    print(json.dumps({key: value for key, value in output.items()
                      if key not in ("history", "by_first", "proofs")}, indent=2))


if __name__ == "__main__":
    main()
