"""Test legality on the reachable suffix of a verified preparation table."""
import json
from collections import Counter
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
S69 = run_path(str(HERE / "69-verify-nonterminal-region.py"))
CHECK, S61, S56, RULES = (S69[k] for k in ("CHECK", "S61", "S56", "RULES"))
cell, deleted, can_place = (S56[k] for k in ("cell", "deleted", "can_place"))
open_neighbors = CHECK["open_neighbors"]


def suffix_accepts(a, b, reference, additional, candidates, proof, initial_mask):
    """Fix the extra walls and check all future projected pawn/stay paths."""
    floor = proof["floor"]
    for w in additional:
        if any(min(p[1], q[1]) >= floor for p, q in RULES["EDGES"][w]):
            return None
    preparation = {(mask, cell(q)): tuple(w) for mask, q, w in proof["preparation"]}
    entries = {(mask, cell(q)) for mask, q, _ in proof["sprint_enters"]}
    todo = [(initial_mask, b)]
    seen = set()
    decisions = 0
    while todo:
        key = mask, q = todo.pop()
        if key in seen or key in entries:
            continue
        seen.add(key)
        assert a[1] - q[1] >= 2
        wall = preparation[key]
        actual = (*reference, *additional,
                  *(v for i, v in enumerate(candidates) if mask & (1 << i)))
        if not can_place(wall, actual, (a, q)):
            return None
        decisions += 1
        successor = mask | (1 << candidates.index(wall))
        todo.extend((successor, r) for r in open_neighbors(q, deleted((*actual, wall))) | {q})
    return decisions


def audit():
    path = HERE / "69-nonterminal-region-certificate.json"
    certificate = json.loads(path.read_text(encoding="utf-8-sig"))
    a, b, prefix = S61["entry"]()
    stats = Counter()
    saved = []
    rejected = 0
    for row in certificate:
        entry = tuple(row["entry"])
        reference = (*prefix, entry, S69["before"], S69["V"](8, 2))
        proof = row["base"]
        floor = proof["floor"]
        candidates = S69["palette"]
        breaks = S69["second_breaks"](a, b, reference, floor, proof, stats)
        for wall in breaks:
            if suffix_accepts(a, b, reference, (wall,), candidates, proof, 1) is not None:
                saved.append((entry, wall))
            else:
                rejected += 1
    assert not saved and rejected == 61

    S68 = run_path(str(HERE / "68-verify-west-aisle-preparation.py"))
    path68 = HERE / "68-west-aisle-preparation-certificate.json"
    tables = json.loads(path68.read_text(encoding="utf-8-sig"))
    checked = accepted_nontrivial = 0
    for row in tables:
        entry = tuple(row["upper_wall"])
        proof = row["base"]
        late = S68["late_first_walls"](a, b, prefix, entry, proof, Counter())
        checked += len(late)
        for (mask, square, wall) in sorted(late):
            remaining_decisions = suffix_accepts(
                a, cell(square), (*prefix, entry), (wall,), S68["candidates"], proof, mask,
            )
            if remaining_decisions is not None:
                saved.append([entry, mask, square, wall, remaining_decisions])
                accepted_nontrivial += int(remaining_decisions > 0)
    assert checked == 138 and len(saved) == 28
    return {
        "stage_69_tested": rejected,
        "stage_69_accepted": 0,
        "stage_68_tested": checked,
        "stage_68_accepted": len(saved),
        "stage_68_accepted_with_remaining_preparation": accepted_nontrivial,
        "stage_68_accepted_cases": saved,
    }


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))
