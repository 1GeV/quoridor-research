# Complete replay of the Vc8 g4 reply frontier

The 57-move opening prefix in [the verification report](vc8-g4-verified.json)
ends with A on c7, B on g4, and stocks (3, 2). A has a forced win from this
reachable position by half-turn 83, counting the first move of the game
as half-turn 1. This claim is about one specific position. A strategy for
reaching it against every earlier B reply remains open.

| B's half-turn-58 reply | Count | Certified deadline |
| --- | ---: | ---: |
| Walls after which A can play Vb3 | 72 | 83 |
| Other walls: Hc3, Vb3, Vb4 | 3 | 65 |
| Pawn moves: f4, g3, g5, h4 | 4 | 67 |

The independent Python verifier reconstructs the prefix from the standard
opening and enumerates the complete set of 79 legal B moves. It checks that
the seven shared policy groups partition exactly the 72 eligible replies.
For the seven remaining moves it checks full-rule strategies against all
opponent replies. Every certificate ends in an A win along a decreasing rank.

After choosing Vb3, A commits to pawn moves. While B has one wall left,
the policy for a group observes the pawn squares, turn and remaining
horizon. It makes the same choice across the group's initial wall layouts
wherever the relevant state is encountered. It may switch to an exact-layout
policy once B spends the wall. The replay checks 277,633 state visits and
894,946 transitions in the shared groups. The seven remaining roots add
12,594 transitions. The seven live-wall tables store 1,752 rows, versus
16,653 rows if the same decisions were stored separately per layout
(89.5% fewer for that part of the policy). This counts policy rows at
equal coverage. Total certificate size and replay time depend on the
exact-layout tails and were not measured against a separate-policy baseline.

## Reproduction

From this directory, use Node.js 24 and Python 3.13:

```sh
python -B verify-vc8-g4.py
```

Compare with [the saved result](vc8-g4-verified.json). The proof extraction
can also be repeated:

```sh
python -B vc8-one-wall-shared-policy.py --fixtures g4 > vc8-one-wall-g4-fixtures-rebuilt.json
node --max-old-space-size=256 vc8-one-wall-shared-policy.mjs vc8-one-wall-g4-fixtures-rebuilt.json vc8-one-wall-g4-complete complete
python -B verify-vc8-g4.py --fixtures exceptions > vc8-one-wall-preparation-exceptions.json
node frontier-solve.mjs vc8-one-wall-preparation-exceptions.json vc8-one-wall-preparation-exceptions-result.json 15 30000 26000 race finish defense-first route-order
python -B verify-vc8-g4.py --fixtures pawns > vc8-g4-pawn-fixtures.json
node --max-old-space-size=320 frontier-solve.mjs vc8-g4-pawn-fixtures.json vc8-g4-pawn-result.json 25 80000 45000 race finish defense-first route-order
python -B verify-vc8-g4.py
```

The grouped search uses horizon 24, up to 12 layouts per route-preserving
group, a 40,000-node singleton cap and a 12,000-node shared-search cap.
The full-rule searches use the limits in the command lines above. Only
independently accepted strategy certificates support the result.

## Continuation

Move one level earlier and enumerate B's replies to A:c6 on half-turn 55.
Compare the number of exact entry positions and the strategy rows saved at
equal legal coverage. Include alternatives that change B's pawn square and
that spend B's wall earlier. Other arrivals and the Vd4 branch remain open.
