# Stage 106 — Full-rule win after a pawn-only seam approach

Use the Stage 100 response to V(c,4) in the exact V(c,8) history. Suppose B spends no walls in the six turns through half-turn 54 after V(d,3). Then A plays b5 on half-turn 55 and wins by half-turn 71, against all later legal B pawn moves and walls. The stocks at A's first b5 move are (3,4).

By Stage 103, B's six moves are ordinary. The verifier computes all nineteen endpoints reachable from f4 by a walk of exactly six edges. It checks that both A at c5 and A's destination b5 are outside this projected set. The following policy works simultaneously for all nineteen squares.

## Reply to b5

For any B pawn move or any wall outside the table, place V(a,7) and then follow b5–b6–b7–b8–b9.

| B reply | A wall | Route after the wall and B's next reply |
|---|---|---|
| H(a,7) | V(b,8) | See the second table |
| H(a,8) | H(b,7) | b5–b6–b7–a7–a8–b8–c8–c9 |
| H(b,7) | V(b,8) | b5–b6–b7–a7–a8–a9 |
| H(b,8) | H(b,7) | b5–b6–b7–a7–a8–a9 |
| V(a,7) | No wall | b5–b6–b7–b8–b9 |
| V(a,8) | H(b,8) | b5–b6–b7–a7–a8–a9 |

A route with no A wall starts immediately.

## After H(a,7) and A's V(b,8)

For a B pawn move or any wall outside the table, place H(c,5) and follow b5–b6–b7–c7–c8–c9.

| B reply to V(b,8) | A wall | Route |
|---|---|---|
| H(c,3) | V(b,4) | b5–b6–c6–c7–c8–c9 |
| H(c,5) or V(b,5) | No wall | b5–b6–b7–c7–c8–c9 |
| H(d,5) or V(b,6) | No wall | b5–c5–c6–c7–c8–c9 |
| V(b,3) or V(b,4) | H(c,5) | b5–b6–c6–c7–c8–c9 |
| V(d,5) and B at c3 or d4 | H(c,5) | b5–b6–b7–c7–c8–c9 |
| V(d,5) and B elsewhere | No wall | b5–c5–c6–c7–c8–c9 |

## Verification

At each B branch, the checker enumerates every geometrically compatible wall and retains it whenever the new board preserves A's route and preserves B's route for at least one projected B square. The possible B positions after a wall are the latter squares. A single observation covers all pawn replies. This observation overestimates those moves by allowing a stay and all two-edge paths through A, so it includes newly enabled diagonals regardless of straight-jump priority.

For each policy wall, the checker verifies compatibility and both route conditions for every represented B square. It also verifies that no next B wall can cut a required edge of the chosen finish, using the goal-component test of Stage 103. Remaining pawn steps obey the same check and the one- and two-edge defender projection. The verifier covers 84 first B observations and 77 second observations after V(b,8). The two sample histories exhibit the different continuations after V(d,5). The longest proved continuation from c5 takes seventeen half-turns.

```powershell
Set-Location '../ongoing'
& 'python' -B '103-verify-seam-guarded-continuation.py'
& 'python' -B '106-verify-seam-pawn-approach-win.py'
```

The V(c,4) seam now has full-rule finishes in the specified guard families of Stages 103–105 and the pawn-only approach family. Other wall layouts at the seam and earlier opening branches remain open.

[Checker](106-verify-seam-pawn-approach-win.py) · [Replay data and two standard-opening histories](106-seam-pawn-approach-win-check.json)

