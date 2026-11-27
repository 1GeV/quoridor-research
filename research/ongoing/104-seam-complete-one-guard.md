# Stage 104 — Completing one west roof guard

Use the Stage 100 approach in the exact V(c,8) history. After half-turn 54, suppose exactly one of H(a,7) and H(b,8) is on the board and the other is a legal A placement. A places the other guard on half-turn 55 and wins by half-turn 79 against every legal B continuation. The premise allows arbitrary legal additional B walls through half-turn 54.

## Proof

By Stage 103, every B pawn move through half-turn 54 was ordinary. B spent at least one wall in those six turns, so B reached its present square in two to five ordinary steps from f4 on the graph after V(d,3). For every square in these layers, B is neither at c5 nor near it via an open edge on the reference graph. The guard on half-turn 55 leaves A at c5 and only deletes edges. Any B pawn move on half-turn 56 is also ordinary.

After half-turn 56, let k be the number of B pawn moves since V(d,3). B made seven actions and spent at most four walls, with exactly one B wall in the roof pair. Then 3 ≤ k ≤ 6 and B has k − 3 walls remaining. The verifier uses Stage 103's four routes. It checks that all edges of the chosen route were preserved by earlier walls, and that no compatible future cut is legal for any projected B pawn square at the turn when it could be played. The same one- and two-edge projection verifies legal pawn progress and excludes B goal arrival. The checker covers 157 combinations of route case, stock and projected B square.

## Pawn contact at d4

The single exception to the projected route test occurs when B is at d4 with k = 4 and the extra walls are H(c,5) and V(b,4). B spent three walls and the full layout is determined. The prescribed route through b3 can fail because B can jump onto b3. The checker replays this exception from the standard opening and uses the following adaptive policy.

| A move | B reply that continues down the table | A route after any other B reply |
|---|---|---|
| c4 | d3 | c4–c3–b3–b4–b5–b6–b7–c7–c8–b8–a8–a9 |
| c3 | b3 | c3–b3–b4–b5–b6–b7–c7–c8–b8–a8–a9 |
| b4 | b5 | b4–b5–b6–b7–c7–c8–b8–a8–a9 |
| b6 | b7 | b6–b7–c7–c8–b8–a8–a9 |
| c7 | c8 | c7–c8–b8–a8–a9 |
| b8 | a8 | b8–a8–a9 |

If B replies a8 at the last row, A wins by a diagonal jump to a9. The checker enumerates all 426 legal B replies across the six decision points and verifies the displayed suffix after each departure from the table. Every line wins within 23 half-turns after B's half-turn 56 reply.

The remaining seam obligation is a continuation from A's half-turn 55 positions where both roof guards are absent, or exactly one is present and the other placement is illegal. The standard root remains open.

```powershell
Set-Location '../ongoing'
& 'python' -B '103-verify-seam-guarded-continuation.py'
& 'python' -B '104-verify-seam-complete-one-guard.py'
```

[Checker](104-verify-seam-complete-one-guard.py) · [Replay data and exact contact history](104-seam-complete-one-guard-check.json)

