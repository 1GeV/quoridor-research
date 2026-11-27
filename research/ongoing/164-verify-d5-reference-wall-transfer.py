"""Recheck two-wall layouts after retaining one wall in the reference policy."""
from collections import Counter
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
PRIOR = run_path(str(HERE / "163-verify-d5-hidden-pair-transfer.py"))
MENU, CELL, REPLAY, ACTIONS, load = (
    PRIOR[key] for key in ("MENU", "CELL", "REPLAY", "ACTIONS", "load")
)
OUTPUT = HERE / "164-d5-reference-wall-transfer-check.json"
REFERENCE_WALLS = ("Ha8", "Hb7", "Va8", "Vb7", "Vb8", "Vd3")


def transfer_on_reference(compiled, hidden, counts):
    return PRIOR["transfer"](compiled, {hidden}, counts)


def prove_on_reference(wall, first_actions, defender, eligible_pairs, stats, saved_menu=None):
    at_c5 = ACTIONS(first_actions[wall])["c5"]
    assert at_c5[:4] == (CELL("c5"), defender, 1, (4, 4))
    board = at_c5[4]
    if saved_menu is None:
        menu, error = MENU["build"](wall, board, {defender})
        assert menu and error is None, (wall, error)
    else:
        menu = saved_menu
    compiled, bound = PRIOR["compile_menu"](board, menu)
    proved = {}
    for pair in sorted(eligible_pairs):
        if wall not in pair:
            continue
        hidden = next(label for label in pair if label != wall)
        pair_state = ACTIONS(at_c5).get(hidden)
        assert isinstance(pair_state, tuple)
        assert pair_state[:4] == (CELL("c5"), defender, 0, (4, 3))
        assert pair_state[4] == MENU["GRAPH"]["add_wall"](board, hidden)
        if transfer_on_reference(compiled, hidden, stats) is None:
            proved["/".join(pair)] = {"reference_wall": wall, "deadline": 46 + bound}
    return menu, proved


def main():
    assert sys.flags.optimize == 0
    inherited = load(PRIOR["OUTPUT"].name)
    va7 = load(PRIOR["PRIOR"]["OUT"].name)
    prefix = inherited["prefix"]
    assert va7["history"] == prefix + ["Va7"]
    root = REPLAY(prefix)
    defender = root[1]
    first_actions = ACTIONS(root)
    generate = sys.argv[1:] == ["--generate"]
    if not generate:
        assert not sys.argv[1:]
        saved = load(OUTPUT.name)

    eligible_pairs = {tuple(pair.split("/")) for pair in inherited["first_failed_tests"]}
    proved = {}
    references = {}
    counts = Counter()
    for wall in REFERENCE_WALLS:
        saved_menu = None if generate else saved["reference_policies"][wall]
        references[wall], additions = prove_on_reference(
            wall, first_actions, defender, eligible_pairs, counts, saved_menu)
        proved.update(additions)
        eligible_pairs -= {tuple(label.split("/")) for label in additions}
    inherited_va7 = {"/".join(pair) for pair in eligible_pairs if "Va7" in pair}
    for key in inherited_va7:
        hidden = next(label for label in key.split("/") if label != "Va7")
        assert hidden in va7["deadlines"]
        proved[key] = {"reference_wall": "Va7", "deadline": va7["deadlines"][hidden]}
    remaining = set(inherited["first_failed_tests"]) - proved.keys()
    total = len(inherited["verified_pairs"]) + len(proved)
    assert total + len(remaining) == inherited["paired_layouts"]

    first_unresolved = Counter()
    for names in remaining:
        a, b = names.split("/")
        first_unresolved.update((a, b))
    result = {
        "prefix": prefix, "new_pairs": proved, "remaining_pairs": sorted(remaining),
        "reference_policies": references, "total_covered_pairs": total,
        "unresolved_by_first_wall": dict(sorted(first_unresolved.items())),
        "counts": dict(counts),
    }
    if generate:
        OUTPUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        assert saved == result
    print("New pair certificates", len(proved), Counter(row["reference_wall"] for row in proved.values()))
    print("Total covered", total, "open", len(remaining), "largest open families", first_unresolved.most_common(13))


if __name__ == "__main__":
    main()
