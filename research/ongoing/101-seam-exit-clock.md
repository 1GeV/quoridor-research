# Stage 101 — Stock-sensitive race bound at the seam exit

Apply the Stage 100 response to V(c,4). A reaches c5 on half-turn 53, and B has the turn. Let $w$ count the B walls played during the five turns between A's V(d,3) repair and A's arrival. Then $0 \le w \le 4$. B's ordinary distance to row 1 is at least $13+w$. If A's pawn stays in columns b and c on rows 5–8 until the game ends, B cannot win before its $(11+w)$-th turn after the arrival.

| Walls B spent | B walls left | Lower bound on B ordinary distance to row 1 | Earliest B turn allowed by the strip projection |
|---:|---:|---:|---:|
| 0 | 4 | 13 | 11 |
| 1 | 3 | 14 | 12 |
| 2 | 2 | 15 | 13 |
| 3 | 1 | 16 | 14 |
| 4 | 0 | 17 | 15 |

The projection also applies if A finishes on row 9 from the strip, since the game then ends before B's next turn. Both players may place legal walls during the continuation.

## Verification

Freeze the wall layout immediately after V(d,3). In the Stage 100 projection every B pawn square at the start of each of the five approach turns lies outside the open neighbors of A's current square. Consequently B makes exactly $5-w$ ordinary pawn moves during the approach. The layout at those turns can only have fewer edges than the reference board. Its starting B distance from f4 to row 1 is eighteen on the reference board. The triangle inequality gives the distance bound on arrival.

For the time bound, let the initial projected set contain every square reachable from f4 by a walk of exactly $5-w$ edges on that board. For each future B turn, close the set under a stay, one open edge, or two open edges via a square where A could be standing. On the first B turn the only such pivot is c5. On later turns every square in the strip is an allowed intermediate vertex. Both kinds of real jump traverse two edges via A's pawn. Deleting edges cannot create a new path of one or two edges. Allowing every two-edge path through a possible pivot includes every real jump even when a wall changes straight-jump priority. The earliest intersection of each projected set with row 1 gives the last table column. The verifier computes these five small reachability layers from the standard-board history.

## A weaker bound for routes outside the strip

While A avoids the a-file, B needs at least $7+\lfloor(7+w)/2\rfloor$ turns to win. In the reference layout the lower wall chain leaves a3–a2 as the only edge from row 3 to row 2. The seam along a and b forbids entry into the a-file from b on rows 3–6. Consider the final entry to the a-file before B crosses into row 2 for the first time. The entry must be at row 7 or higher. From this entry until row 2, B stays in the a-file and cannot jump downward because A is outside that file. B needs at least six turns after this entry to reach row 1. The first upper a-file entry must be at least $7+w$ reference edges from B's arrival square. The pre-arrival distance from f4 to the upper a-file is twelve, and B used $5-w$ ordinary steps during the approach. B's first turn after A arrives at c5 cannot jump because every projected B square is outside c5's open neighbors. So the first entry takes at least $1+\lceil(6+w)/2\rceil=1+\lfloor(7+w)/2\rfloor$ turns. Summing these bounds proves the estimate.

The unresolved part of the V(c,4) line is a route or adaptive policy that reaches row 9 within the applicable clock across the resulting wall layouts.

[Checker](101-verify-seam-exit-clock.py) · [Layer bounds](101-seam-exit-clock-check.json) · [Exact arrival history](100-d5-seam-transfer-check.json).
