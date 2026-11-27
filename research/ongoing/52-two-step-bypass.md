# A two-step bypass with one optional lower wall

Use the standard grid and ordinary static goal distances. B has just placed its second wall affecting the upper strip of a Stage 49 seed. The following test gives a continuation when the one-step sidestep is unavailable. It also applies to any position satisfying the listed hypotheses.

1. A is to move at cell x in row s. Put l=9−s>0. A has an open two-edge lateral path x, y, z along row s. The vertical path from z to row 9 is open. All these edges lie in the upper strip.
2. B's ordinary distance d to row 1 is at least l+1. The current row gap, A minus B, is at least three.
3. For every legal ordinary B pawn move after A takes y that leaves B at ordinary distance exactly l, the resulting row gap is at least three. At that state A has a wall left and can legally place a wall which preserves y–z and all the remaining vertical edges from z. That wall makes B's ordinary goal distance at least l+2.

**Theorem.** A can win in at most l+3 A turns, or force a third B wall affecting the upper strip before the win. A spends at most one wall in the continuation. If d≥l+2, the last hypothesis is vacuous, and the bound is l+2 A turns with no A wall.

## Proof

A takes the first lateral step to y. B starts at least three rows below A at distance at least l+1≥2. B cannot jump or win on this reply. If B plays a third upper wall, the second conclusion has occurred. Otherwise the remaining bypass and the vertical path are open. An ordinary move can reduce B's distance by at most one, and a lower wall cannot reduce it. The distance is now at least l, and the gap is at least two.

If the distance is at least l+1, A takes z. Before B replies, the gap is still at least two, A can climb directly to row 9, and B's distance exceeds the number l of remaining A turns. The Stage 49 distance argument applies. In the absence of a third upper wall, A can keep taking the vertical steps.

If the distance is exactly l, the event followed an ordinary B pawn move. Apply the wall in hypothesis 3. B starts its next turn a gap of at least three below A and at distance at least l+2, so it cannot jump or finish. If that reply is not an upper wall, A moves to z. The gap is at least two and B's distance is at least l+1, so the same distance argument applies.

The total is two lateral steps and l forward steps, with one possible intervening A wall. No move by A uses a jump. Each lateral destination is unoccupied by the row gap. Wall placements are checked in the actual layout and both static routes are required.

## Local use at the sparse cuts

After H(d,r) cuts A's route on e and A sidesteps east to f, the common two-wall obstruction is H(f,u) while A is still on row s≤r and u≥s. If these are B's only upper walls, the two-edge lateral route f→g→h on row s and the h-file vertical route are open. The test uses the actual lower graph. When d=l+1, there are at most four ordinary B moves to consider and at most 128 wall slots to test for each distance-decreasing move. The symmetric west bypass uses d→c→b.

In the Stage 50 example s=7, l=2, B is on d3 at distance 3, and the only move reducing its distance to 2 is c3. The gap there is four, and H(b,2) gives distance 4. This is one instance of hypothesis 3. The bound is a further reduction of the full-stock frontier conditional on the stated local test.

Lean checks the numerical margins assuming the stated bounds on each distance and row change. [Lean source](52-two-step-bypass.lean) · [Log](52-two-step-bypass.log)

[Stage 49](49-full-stock-sidestep.md) · [Stage 50](50-second-wall-recovery.md)

