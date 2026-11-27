# Stage 117. Full-rule wins in four exceptional two-wall layouts

Use the Stage 100 approach. Suppose B's two walls through half-turn 54 are one of the pairs below. A wins by half-turn 87 against every subsequent legal reply, across all projected B squares.

| Early B walls | A move on half-turn 55 | B immediate wall observations verified |
|---|---|---:|
| H(a,8) and V(b,5) | V(b,7) | 68 |
| V(a,7) and V(b,5) | c4 | 72 |
| V(a,8) and V(b,5) | H(a,7) | 71 |
| H(c,5) and V(b,4) | c4 | 76 |

Stages 114–116 cover every immediate pawn reply to these moves. The new checker covers every legal immediate wall reply. For the first three rows and for B away from d4 in the last row, the checker verifies an ordinary route with at most one optional A wall. The policy may depend on the observed B square. The tests preserve both routes for an A wall and rule out all legal route cuts and pawn interference for the remaining suffix.

## The B d4 case

After c4, if B was at d4 and spends a wall, A goes through c3–b3–b4–b5–b6–b7. For each possible B first wall, the verifier checks the remaining route after every prescribed A step. It projects B with an explicit distinction between making a pawn move and spending its last wall. Every A move is legal, and B cannot reach row 1 during the approach or on the first reply to b7. A keeps its three walls.

At the following A turn, Stage 116 already covers all positions at its stock-indexed B squares on the corresponding final layout. The verifier checks the additional endpoint positions individually. The check includes 498 new layout-and-square pairs with one B wall left and 18,214 with zero left. The new cases finish within eleven half-turns. The most expensive reused Stage 116 finish takes nineteen half-turns. The six-step route through b7 followed by B's reply takes twelve half-turns, yielding the bound of 31 after half-turn 56.

The 153 projected two-wall layouts with at least one west guard are covered by Stage 105, and the four layouts here are disjoint. In the remaining families from Stage 113, the immediate pawn reply is covered. Full continuation after B's immediate third wall is the outstanding two-wall obligation there.

```powershell
Set-Location '../ongoing'
& 'python' -B '117-verify-seam-four-two-wall-wins.py'
```

[Checker](117-verify-seam-four-two-wall-wins.py) · [Replay](117-seam-four-two-wall-wins-check.json)

