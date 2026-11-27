"""Replay the rank-six preparation from all Stage 60 and pawn entries."""
import argparse
from collections import Counter
import json
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
S65 = run_path(str(HERE / "65-verify-rank-six-preparation.py"))
S61, S56 = S65["S61"], S65["S56"]
lower, can_place, deleted = (S65[name] for name in ("lower", "can_place", "deleted"))
ordinary_candidates = S65["palette"]
expanded_candidates = (*ordinary_candidates, ("H", 1, 2), ("H", 1, 3), ("H", 1, 4),
                       ("H", 2, 2), ("H", 3, 2), ("H", 4, 2), ("H", 5, 2),
                       ("V", 2, 1), ("V", 1, 5), ("V", 2, 2), ("V", 2, 3),
                       ("V", 2, 4), ("H", 6, 2))
first_wall_exceptions = {
    ("H", 6, 2): ("H", 8, 2),
    ("H", 7, 2): ("V", 4, 3),
    ("V", 6, 2): ("V", 4, 3),
}
extended_entries = {("H", 1, 3), ("V", 1, 1), ("V", 1, 4), *first_wall_exceptions}


def run(make_certificate=False):
    a, b, initial = S61["entry"]()
    a_wall = ("H", 6, 2)
    entries = {(S56["describe"](q),): (q, initial) for q in S56["movable"](b, a, deleted(initial))}
    assert len(entries) == 3
    for w in lower:
        if can_place(w, initial, (a, b)):
            entries[w] = (b, (*initial, w))
    assert len(entries) == 84
    path = HERE / "66-rank-six-lower-entry-certificate.json"
    certificate = [] if make_certificate else json.loads(path.read_text(encoding="utf-8-sig"))
    saved = {tuple(row["entry"]): row["table"] for row in certificate}
    assert len(saved) == len(certificate)
    counts = Counter()
    for entry, (b, layout) in sorted(entries.items()):
        assert S61["upper_ranks"](deleted(layout)).get(a) == 6
        replies = S65["initial_replies"](a, b, layout, first_wall_exceptions.get(entry, a_wall))
        if make_certificate:
            candidates = expanded_candidates if entry in extended_entries else ordinary_candidates
            table = S65["generate"](a, replies, candidates)
            saved[entry] = table
            certificate.append({"entry": entry, "table": table})
        S65["replay"](a, replies, saved[entry], counts)
        S65["distance_to_south"].cache_clear()
    assert saved.keys() == entries.keys()
    if make_certificate:
        path.write_text(json.dumps(certificate, separators=(",", ":")), encoding="utf-8")
    return {"initial_lower_wall_entries": 81, "initial_pawn_entries": 3, **counts,
            "finishing_half_turn_bound": 19 + 2 * (6 + counts["max_preparation_wall_count"])}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--generate", action="store_true")
    arguments = parser.parse_args()
    print(json.dumps(run(arguments.generate), indent=2))
