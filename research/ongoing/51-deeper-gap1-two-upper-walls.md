# The deeper gap-1 cut also forces two upper walls

In the standard opening follow the Stage 43 straight race for five rounds. A reaches e6 and B reaches e3. A places H(d,1) on half-turn 11. The only wall is H(d,1), B is to move, and stocks are (9,10). The reflected cut H(e,1) has the reflected policy.

**Theorem.** A can force a second upper wall by half-turn 22 or win by half-turn 23. An upper wall deletes an edge with both endpoints in rows 6–9. A uses at most two further walls. This covers the third sparse first live cut of Stage 48.

Use the Stage 49 distance argument with three upward steps remaining at e6. B moving first must have ordinary distance at least four for A to enter the argument before B acts. A moving first needs B's ordinary distance at least three. A laterally bypasses the first upper wall cutting its current straight route. If a second upper wall is placed, the first alternative of the theorem has occurred.

## The lower preparation at e2

When B reaches e2 with no wall below the upper strip other than H(d,1), A may place H(f,1). This is legal. A has an upper route, and B keeps a lower route via h2. The only remaining crossings of gap 1 are a, b, c, h and i. B needs at least three ordinary moves to finish from e2.

After H(f,1), a B move to d2 is answered by H(b,1), leaving crossings on a, h and i. A B move to f2 is answered by H(h,1), retaining a, b and c. Either extension is legal and makes B need at least four ordinary moves from its current cell. If B moves up to e3 instead, B needs at least four ordinary moves without another extension. A can enter the distance argument immediately if its current straight route is open. If its route has just been cut by the sole upper wall, an initial lateral step is safe whenever B's distance is already at least four.

## Replies from the cut

Write B1, A1, B2, A2 and so on for turns after the cut.

- If B1 moves west to d3 or north to e4, A starts the open sprint. From d3 B needs two descents and at least one lateral step. From e4 it needs at least three descents.
- If B1 goes to f3, A1 is H(f,1). B needs at least four moves, because it must go two files laterally to reach an open crossing and descend two rows. A enters the distance argument on B2.
- If B1 is a wall leaving the e-file sprint open, A starts that sprint. B remains at e3 and needs at least three ordinary moves.
- If B1 cuts the e-file sprint, A1 takes the available lateral bypass. If B2 moves to e4, A starts the open sprint. If B2 goes to d3, A2 is H(b,1), so B needs at least two lateral steps to reach a crossing and two descents. If B2 goes to f3, A2 is H(f,1), with the same bound. In either case A enters the distance argument on B3. If B2 goes to e2, A2 is H(f,1), followed by the lower preparation on B3/A3. If B2 is a wall and the sprint in A's new file stays open, A can start that sprint, since B remains at e3 with distance at least three.
- If B1 goes down to e2, A1 is H(f,1). If B2 goes to d2, f2, or e3, use the lower preparation. If B2 leaves the sprint open by placing a wall, A starts the sprint at once, since B at e2 still needs at least three moves. If B2 cuts the sprint, A2 takes the available lateral bypass, and A handles B3 by the lower preparation. If this B3 is a wall leaving the new sprint open, A starts it, since B still needs at least three moves from e2.

In the branch B1 upper wall, B2 e2, A2 H(f,1), a B3 wall leaving the new sprint open has the same analysis. This exhausts the legal B pawn replies in the preparation. Further B walls before an A lower extension can occur only after the policy has already entered the distance argument or met the second-upper-wall condition. The ordinary graph lower bounds therefore hold even if B places arbitrary further lower walls, and the needed lower extensions are compatible with the actual prior walls.

The initial gap is three. An initial A lateral bypass follows a B wall. The lower placements are made after B descends to e2, moves laterally, or stays in the case of the initial proof branches covered above. B cannot jump in this preparation. Every bypass destination is unoccupied. The Stage 49 gap invariant then applies once A begins the vertical sprint.

At most two A placements and one lateral step precede or interrupt the three advancing actions. Six A actions after half-turn 11 give half-turn 23. With full stocks, an ongoing branch can still use the Stage 49 adjacent-file policy whenever its stated distance margin holds.

[Stage 48](48-fast-exit-classification.md) · [Stage 49](49-full-stock-sidestep.md)

