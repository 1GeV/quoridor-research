# Stage 116. Full-rule win from the c4/d3 seam contact

Start from the exact position on half-turn 56 in Stage 114. The early B walls are H(c,5) and V(b,4). A is at c4 and B at d3. A has the turn and the reserves are (3,2). A wins by half-turn 87 against every legal B continuation.

Stage 115 forces a win or reaches b7 in eleven half-turns with A's three remaining walls intact. In the arrival case, let B take its next turn. The verifier projects B's square separately after zero, one and two wall turns since the contact position. It starts with exact replies at each departure from the jump exchange. On each subsequent B turn it propagates pawn moves on the reference graph and increases the wall count on a stay. It counts an ordinary edge or any two-edge path through A as a possible move. Walls can only delete edges, so the projection includes all actual moves. The projected layers have fifteen, twelve and eight squares.

| B walls spent since c4/d3 | B walls left | Finish after B's reply to b7 |
|---:|---:|---|
| 0 | 2 | A places V(a,7) and follows b7–b8–b9. |
| 1 | 1 | The checker verifies 907 projected layout-and-square pairs, with a maximum bound of nineteen half-turns. |
| 2 | 0 | The checker verifies 22,047 projected layout-and-square pairs, with a maximum bound of seventeen half-turns. |

For one or two walls spent, the verifier enumerates the compatible additions and retains only combinations in which both current goal routes exist. With one B wall left, most cases admit an ordinary route, sometimes after an A wall. The remaining cases enumerate B's replies to an A move. If B spends the final wall, the checker uses the exact fixed layout and zero B reserve. In the two pawn-contact cases after H(a,7) or H(b,7), one further prescribed A move handles the remaining defender pawn reply. Every B continuation at those decision points is checked.

With no B walls left, the verifier first tries a direct goal move or an ordinary route. For the two residual combinations with B at b5 and the extra pairs H(a,7) with V(b,7), and H(a,8) with V(b,7), the verifier proves a pawn-only win within seventeen half-turns. It recursively checks existence at A nodes and all legal pawn moves at B nodes, decreasing the horizon each turn. The actual continuation can follow this policy with A's unused walls.

The contact bound is eleven half-turns to b7, one B reply and nineteen half-turns for the finish. Together with Stages 113 and 114, every projected layout with two early B walls now admits a prescribed A move followed by a full-rule win after every immediate B pawn reply. The conditional branches still require coverage of B placing a third wall immediately. The standard opening remains open.

```powershell
Set-Location '../ongoing'
& 'python' -B '115-verify-seam-d3-lower-crossing.py'
& 'python' -B '116-verify-seam-d3-full-win.py'
```

[Checker](116-verify-seam-d3-full-win.py) · [Replay data](116-seam-d3-full-win-check.json) · [Two-wall layout transfer](113-seam-two-wall-pawn-transfer.md)

