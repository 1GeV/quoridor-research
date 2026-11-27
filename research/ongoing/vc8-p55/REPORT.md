# Quoridor Vc8 frontier after half-turn 55

The research position follows the exact first 55 half-turns in
`vc8-g4-verified.json` from the source snapshot. A is on c6, B is on g5,
B moves next, and the reserves are (3, 2). Independent replay certifies
79 of B's 79 legal replies. A has a forced win by half-turn 83.
The perfect-play outcome of the standard opening remains open.

## Coverage

| B reply | Certified finish by half-turn |
| --- | ---: |
| All 75 wall placements | 81 |
| f5 | 79 |
| g4 | 83 |
| g6 | 79 |
| h5 | 79 |

Each wall reply permits A:c7. Eight groups share a pawn policy while
B has one wall left. The g4 reply reuses the archived proof after A:c7.
The targeted scan used A:Vb3 after each of f5, g6 and h5, then tested
a pawn-only continuation against B's full wall stock. The independent
checker restores A's actual wall stock and covers every B reply.

## Exact reuse after the last wall

Interchanging B's two placements can reach the same complete wall
layout. The packed checker replays the union of the reached pawn states
for each such layout and rechecks the rank requirement on every incoming
edge. Across all 75 wall replies, tail rows went from
277,108 to 169,080. Compact
JSON went from 5,026,370 to 3,124,510
bytes. The same zlib level on a single stream for each format took
145,930 and 42,696
bytes respectively. The median of three independent checks for each
format was 8.18 and 6.39 seconds. The timings
exclude enumeration of the starting frontier and cover the wall cohort.
The compression experiment concerns certificate storage and replay.
It does not measure time to discover a strategy or establish an opening
reduction for distinct wall layouts.

## Reproduce

Use the [source snapshot](https://github.com/1GeV/quoridor-research/tree/research-2026-11-27-r1),
Node.js 24, and Python 3.13. Extract the contents of this bundle into
`research/ongoing` in a disposable copy of the snapshot. This overlays
the shared policy scripts and the independent frontier checker. The frontier checker skips unrelated wall placements when the
winning player's certificate specifies a pawn move. It still enumerates
all legal defending moves.

```sh
python -B vc8-p55.py verify
python -B vc8-p55-pack.py verify
```

To regenerate the certificates from the search programs, work from this same directory:

```sh
python -B vc8-p55.py wall-fixtures > vc8-p55-wall-fixtures.json
node --max-old-space-size=320 vc8-one-wall-shared-policy.mjs vc8-p55-wall-fixtures.json vc8-p55-wall partial
python -B vc8-p55.py pawn-fixtures > vc8-p55-pawn-fixtures.json
node --max-old-space-size=320 frontier-solve.mjs vc8-p55-pawn-fixtures.json vc8-p55-pawn-result.json 17 80000 45000 race finish defense-first route-order
python -B vc8-p55-lift.py fixtures > vc8-p55-pawn-restricted-fixtures.json
node --max-old-space-size=320 frontier-solve.mjs vc8-p55-pawn-restricted-fixtures.json vc8-p55-pawn-restricted-result.json 19 36000 14000 race finish defense-first route-order direct-horizon
python -B vc8-p55-lift.py repair-fixtures > vc8-p55-pawn-repair-fixtures.json
node --max-old-space-size=320 frontier-solve.mjs vc8-p55-pawn-repair-fixtures.json vc8-p55-pawn-repair-result.json 26 50000 18000 race finish defense-first route-order direct-horizon
python -B vc8-p55-lift.py lift > vc8-p55-pawn-lifted-result.json
python -B vc8-p55-pack.py pack
python -B vc8-p55.py verify
python -B vc8-p55-pack.py verify
```

The initial pawn searches ran out of budget. The targeted scan fixed
the first A move and left both B walls available. The result concerns
this reachable position and its descendants. Each earlier decision
requires its own coverage proof before the result applies there.
