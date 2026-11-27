# Vc8 shared strategy while B retains one wall

## Verified result

Take the Stage 256 standard-opening prefix up through A:c7 on half-turn 57,
with B on g4. B spends a wall on half-turn 58, and A plays Vb3 on half-turn 59.
B then has one wall left. The verifier reconstructs a legal 59-half-turn
history for each root.

- The six walls Ha1, Ha7, Ha8, Hb1, Hc1 and Hd1 preserve c7–c8. They share
  one A pawn policy until B spends its last wall. A wins by half-turn 83
  in all six layouts. Independent replay covers 17,667 state visits and
  46,921 checked transitions across these layouts.
- The two earlier cuts Hb7 and Hc7 likewise share a separate pre-spend
  pawn policy for this same g4 arrival. These two controls were already
  known wins. Their joint replay covers 91,980 checked transitions.

Until B spends its wall, the certificate chooses by both pawn squares,
turn and remaining time. It does not read which initial wall was played.
The search admits all B pawn moves from all represented layouts. Its
common A pawn step must be legal in each layout. After the last wall
the certificate can switch to a policy for the exact observed layout.
The independent Python replay starts from each concrete history,
checks every legal B pawn move and wall placement, and checks the
chosen legal A move and decreasing rank. A uses no more walls after Vb3.

## Scope

This is a pilot at B=g4. It searches up to 24 additional half-turns, caps
singleton searches at 40,000 nodes and each joint trial at 12,000 nodes,
and stops expanding a group once it contains six layouts. Search results
outside the replayed groups are diagnostics. Other B squares and pawn
replies on half-turn 58 remain open. A useful next bounded experiment
would try another defender square or broaden the route-preserving group
and compare certificate rows and verifier time at equal coverage.

## Reproduction

From this directory, with Node and Python 3.13 available, run:

    python -B vc8-one-wall-shared-policy.py --fixtures g4 > fixtures.json
    node --max-old-space-size=256 vc8-one-wall-shared-policy.mjs fixtures.json cut.json
    node --max-old-space-size=256 vc8-one-wall-shared-policy.mjs fixtures.json preserve.json preserve
    python -B vc8-one-wall-shared-policy.py --verify cut.json
    python -B vc8-one-wall-shared-policy.py --verify preserve.json

The corresponding saved check files are
vc8-one-wall-shared-policy-g4-check.json and
vc8-one-wall-shared-policy-g4-preserve-check.json.
