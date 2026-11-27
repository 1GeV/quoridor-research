"""Verify the reorder of the Stage 18 lexicographic construction."""
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent

with redirect_stdout(io.StringIO()) as verifier_output:
    witness = run_path(str(HERE / "18-verify-cutting-counterexample.py"))
    original_report = json.loads(verifier_output.getvalue())

opening, race, move_prefix, cell, cut = (
    witness[name] for name in ("opening", "race", "move_prefix", "cell", "cut")
)
SLOTS, compatible, can_place = (witness[name] for name in ("SLOTS", "compatible", "can_place"))

first_a, first_b = opening[0]
reordered = [(first_a, "e8"), ("e2", "e7"), ("e3", "e6"), ("e4", first_b)]
reordered.extend(opening[1:])
correction_pawns, correction_layout, correction_stocks = move_prefix(reordered[:4])
assert correction_pawns == list(map(cell, ("e4", "e6"))) and correction_stocks == [9, 9]
assert correction_layout == [first_a, first_b]
for index in range(3, len(reordered)):
    pawns, placed, _ = move_prefix(reordered[:index + 1])
    b_played = placed.pop()
    assert b_played == min(w for w in SLOTS if w[0] == "V" and compatible(w, placed))
    assert can_place(b_played, placed, pawns)
reordered.extend(race[3:])
assert len(reordered) == len(opening + race)
assert move_prefix(reordered) == move_prefix(opening + race)
pawns, placed, _ = move_prefix(reordered)
assert can_place(cut, placed, pawns)
print(json.dumps({"identical_full_state": True, "correction_pairs": reordered,
                  "first_cut_half_turn": 2 * len(reordered) + 1,
                  "verified_finish_half_turn": original_report["forced_A_finish_at_half_turn"]}, indent=2))
