# Two adjacent center edges cannot both be guarded by paired e-preserving walls

Write H(c,r) for a horizontal wall spanning files c and c+1 across gap r, and V(c,r) for a vertical wall spanning rows r and r+1 across the boundary after file c. To guard an open e-file edge means to make both wall slots deleting that edge geometrically incompatible. A wall is neutral here if it preserves every e-file edge.

**Theorem.** Starting from the standard empty board, suppose B responds to A's first neutral wall with any neutral wall. A can, using at most one more neutral wall, make it permanently impossible to guard both e1–e2 and e2–e3 using neutral walls. At the time of this obstruction, all e-file edges are still open.

## Proof

Against H(d,r), the only neutral walls making it incompatible are H(c,r), which overlaps it, and V(d,r), which crosses it. Against H(e,r), the corresponding walls are H(f,r) and V(e,r). Thus, if H(d,r) is compatible while both of its neutral guards are incompatible, any further neutral wall leaves H(d,r) compatible. Further wall placements cannot make either guard compatible.

A opens H(b,1), which obstructs H(c,1). It leaves H(d,1) compatible. Every wall in the following cases is played with pawns still at e1 and e9, so a geometrically compatible neutral wall preserves both static routes.

| B's first neutral wall | A's next neutral wall | Compatible attack left without any compatible neutral guard |
|---|---|---|
| V(d,1) or V(d,3) | H(b,2) | H(d,2) |
| V(d,2) | No further wall required | H(d,1) |
| Any other compatible neutral wall | V(d,2) | H(d,1) |

In the first row V(d,1) and V(d,3) each overlap V(d,2), and H(b,2) overlaps H(c,2). In the other two rows V(d,2) overlaps V(d,1) and H(b,1) already overlaps H(c,1). The only neutral placements geometrically incompatible with V(d,2) are V(d,1), V(d,2), and V(d,3). The crossing H(d,2) is excluded by neutrality. This proves the legality and exhaustiveness of the moves in the table.

This is an obstruction to permanent geometric protection within a specified class of paired wall policies. A compatible attack at a future pawn configuration still has to pass the static route rule. This theorem places no restriction on a B strategy that answers H(b,1) with a pawn move or cuts an e-file edge.

More generally, for protected gaps r and r+1 with 1≤r≤7, replace the opening by H(b,r). Use the same argument with all listed rows increased by r−1 and omit unavailable boundary slots. Stage 33 gives the distance-two obstruction and proves a sufficient protection policy for more widely separated targets.

[Geometry diagnostic](32-two-gap-geometry.mjs) · [Output](32-two-gap-geometry-check.json)
