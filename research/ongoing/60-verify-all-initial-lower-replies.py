"""Check the weaker augmented-route premise and both final replacement tables."""

import json
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PROBE = run_path(str(HERE / "59-verify-first-lower-replies.py"))


def augmented_routes(walls, candidates, a):
    layout = list(walls)
    for candidate in candidates:
        if not PROBE["compatible"](candidate, layout):
            return False
        layout.append(candidate)
    closed = PROBE["deleted"](layout)
    bank = {(file, 1) for file in range(1, 10)}
    queue = list(bank)
    for p in queue:
        for q in PROBE["neighbors"][p]:
            if q not in bank and PROBE["edge"](p, q) not in closed:
                bank.add(q)
                queue.append(q)
    return len(bank) == 81 and PROBE["goal_distance"](a, 9, closed) is not None


def check():
    original_results = PROBE["run"]()
    (a, b), initial, _ = PROBE["PROOF"]["move_prefix"](PROBE["ROOF"]["prefix"])
    after_start = (*initial, PROBE["start_wall"])
    original = tuple(PROBE[name] for name in ("center", "east_end", "west_gate"))
    alternatives = {
        ("H", 1, 3): (
            ("H", 1, 1), ("H", 3, 1), ("H", 5, 1), ("H", 7, 1),
            ("H", 6, 2), ("H", 8, 2),
        ),
        ("H", 7, 2): (
            ("V", 1, 1), ("V", 1, 3), ("H", 2, 1), ("H", 4, 1),
            ("H", 6, 1), ("H", 8, 1),
        ),
    }
    original_route_only = []
    replacement = []
    for wall in original_results["unresolved_lower"]:
        layout = (*after_start, wall)
        if augmented_routes(layout, original, a):
            original_route_only.append(wall)
            continue
        candidates = alternatives[wall]
        assert augmented_routes(layout, candidates, a)
        replacement.append({
            "B_wall": wall,
            **PROBE["construct_table"](a, b, layout, candidates, connected=False),
        })
    assert len(original_route_only) == 6 and len(replacement) == 2
    categories = original_results["counts"]
    max_preparation = max(
        original_results["maximum_replacement_preparation"],
        *(item["audit"]["longest_preparation"] for item in replacement),
    )
    assert max_preparation <= 6
    return {
        "upper_replies": categories["upper"],
        "lower_replies_with_original_table": categories["original_table"] + len(original_route_only),
        "lower_replies_with_replacement_tables": categories["replacement_table"] + len(replacement),
        "maximum_remaining_preparation": max_preparation,
        "original_route_only": original_route_only,
        "replacement_tables": replacement,
    }


if __name__ == "__main__":
    print(json.dumps(check(), indent=2))

