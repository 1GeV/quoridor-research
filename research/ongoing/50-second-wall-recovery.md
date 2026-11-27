# A faster first bypass and a recovery after the second upper wall

Use the sparse Stage 47 seeds. Let k=1 or 2, let n=k+1, and start with A on e(8−k), B on e(k+1), H(d,k) as the only wall, and B to move. Stocks are (9,10). The cut was on half-turn 15−2k. Reflecting the files handles H(e,k).

## A forces two upper walls or finishes by half-turn 21

An upper wall deletes an edge with both endpoints in rows 8−k through 9. A has a policy using at most one more wall that forces a second upper wall by half-turn 20 or wins by half-turn 21. This gives four A actions from the e7/e2 cut and five from the e6/e3 cut. For the e7/e2 cut the existing frontier verifier has independently certified the same deadline against B with one wall remaining.

When B1 is a pawn move or leaves A's original sprint open, use the corresponding preparation and distance argument of Stage 49. A spends at most one action on a lower extension and at most one action on a lateral move before its n upward steps, as long as at most one upper wall has appeared.

Suppose instead that B1 cuts A's initial sprint. A1 immediately moves laterally onto the unaffected neighboring file. The row gap is at least three, so B2 cannot jump.

- If B2 moves up to e(k+2), B still needs at least k+2 ordinary moves to row 1. It must gain k+1 rows and make a lateral move to avoid the lower cut. A begins its n-step sprint.
- If B2 moves west to d(k+1), A2 places H(b,k). B's closest open crossing of gap k is now on f, two files away. If B2 moves east to f(k+1), A2 places H(f,k). Its nearest open crossing is now on h, two files away. In both cases B has a legal route across the unblocked part of gap k, and A's upper sprint stays open. After A2, B is to move at ordinary distance at least k+2=n+1. A enters Stage 49's distance argument directly on B's turn.
- If B2 places a wall, B remains on e(k+1) at ordinary distance at least n. A begins advancing if the sprint remains open. If the new wall hits that sprint it is already the second upper wall.

The only B2 pawn destinations are the three listed, since H(d,k) closes the south edge. The distance argument handles every further pawn reply and every lower wall. With at most one upper wall the sprint is unobstructed after A1 in this last branch. A uses at most n+2 actions in total. Adding twice this number to 15−2k gives half-turn 21. The row gap for the distance argument follows from the A1 lateral move sharing a round with a wall and any A2 extension sharing a round with a lateral B move.

## Recovering after H(f,8) in the Stage 49 obstruction

Use the k=2 seed and the following exact continuation.

| Action | Move |
|---|---|
| B1 | d3 |
| A1 | e7 |
| B2 | H(d,8) |
| A2 | f7 |
| B3 | H(f,8) |

Both upper walls are compatible and preserve B's route through c3 and A's route through h7. The second upper wall leaves A on f7 with neither adjacent file providing a clear vertical route. A3 plays g7, intending to take one more lateral step to h7 and then advance twice.

If B4 places an upper wall, B has spent a third upper wall. If B4 makes any other wall placement, B stays on d3 at ordinary distance at least three and A4 steps to h7. If B4 moves to e3 or d4, B's ordinary distance is still at least three, and A4 again steps to h7. Each of those branches enters Stage 49 with A having two straight steps left, B to move at distance at least three, and a row gap of at least three. The fixed route finishes on half-turn 23 unless B adds a third upper wall.

The sole remaining B4 pawn move is c3. A4 answers H(b,2). This wall preserves A's route through h7, leaves B a route through a3 and then down file a, and closes c3–c2. B now needs at least four ordinary moves, including two lateral steps before crossing gap 2 and two descents. On B5 no jump is possible and a move can lower this distance by at most one. A5 goes to h7 and has two steps left. B is at ordinary distance at least three with a row gap of at least three. A then finishes on half-turn 25 unless B adds a third upper wall. Lower B walls in these branches cannot shorten B's path or affect A's prescribed cells and edges.

This supplies a response after the second upper wall in the stated continuation. In other second-wall branches Stage 49 applies whenever an adjacent straight route remains available. Full-stock outcomes for both seeds remain open.

[Stage 47](47-sparse-low-cut-second-wall.md) · [Stage 49](49-full-stock-sidestep.md) · [Frontier verifier](frontier-solver.md)

