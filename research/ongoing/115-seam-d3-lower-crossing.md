# Stage 115. Forced arrival at b7 after the c4/d3 contact

Start from the exact Stage 114 position on half-turn 56 after H(c,5) and V(b,4) and the reply d3 to A c4. The pawns are A c4 and B d3. A has the turn and the reserves are (3,2).

A can force either a win or arrival at b7 with B to move within eleven half-turns. A spends no walls. In the arrival branch B is outside the open neighbors of b7 on the reference layout. The certificate gives the projected B squares for each branch.

| A action | B reply that continues the jump exchange | A route after any other B reply |
|---|---|---|
| c3 | b3 | c3–b3–b4–b5–b6–b7 |
| b4 | b5 | b4–b5–b6–b7 |
| b6 | b7 | b6–b7 |
| b8 | Every reply has a win | See below |

The b4 response to b3 is a diagonal jump. The b6 and b8 responses on the exchange are straight jumps. Each is verified on the exact layout. After b8, A has a legal goal move after every B reply except H(a,8) and H(b,8). After H(a,8) use c8–c9. After H(b,8) use a8–a9. Both routes survive all later B moves.

For each departure from the jump exchange the verifier checks every compatible wall against the remainder of the route and the two required goal components. It projects future defender moves by stays, ordinary edges and two-edge paths via A. Each prescribed A destination is vacant and the defender's projection avoids row 1. This verifies 324 exact replies across the four exchange points and the arrival routes following the first three. From the projected squares at arrival, B is never adjacent to b7 in the reference graph. Subsequent edge deletions preserve that separation.

The outstanding contact obligation is a full-rule finish from the b7 arrivals, keeping the correlation among the prior B walls, the defender square and its remaining reserve. The broader two-wall obligation includes the immediate B wall replies in the conditional Stage 113 families.

```powershell
Set-Location '../ongoing'
& 'python' -B '115-verify-seam-d3-lower-crossing.py'
```

[Checker](115-verify-seam-d3-lower-crossing.py) · [Exact history and branch replay](115-seam-d3-lower-crossing-check.json)

