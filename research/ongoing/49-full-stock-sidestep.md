# A full-stock continuation until both adjacent straight routes are unavailable

Use either sparse position in Stage 47. Let k=1 or 2, put n=k+1, and start with A on e(8−k), B on e(k+1), and H(d,k) as the only wall. Stocks are (9,10) and B moves next. The same claims apply after reflecting the files.

**Theorem.** A has a policy using at most two further walls. It wins by half-turn 41 or reaches an A turn with the following properties.

1. A's straight route in its current file has been cut.
2. Neither neighboring file offers an open lateral edge from A's cell followed by open vertical edges all the way to row 9.
3. B has placed at least two walls since the live cut that each delete an edge with both endpoints in the initial upper strip (rows 8−k through 9). The obstruction occurs before A spends an action trying to leave the strip.

In particular A wins by half-turn 23 if fewer than two B walls affect the upper strip before then. Against full stocks, the policy continues after the second defending wall whenever it can still take an open lateral edge directly onto a file whose remaining vertical route is open. It may continue after further walls under the same rule.

## Maintaining the distance margin in the upper strip

Let h be A's current row, let l=9−h, and let d be B's ordinary graph distance to row 1, ignoring pawn occupancy and including all already placed walls. Suppose A is at least one row above B. When A has an open straight route on its own turn and d≥l, it steps north. Before B's reply the row gap is now at least two. Unless the game has ended, B is now to move with d>l and A's straight route still open.

On such a B turn, B cannot jump. If B moves its pawn, the distance d falls by at most one, so A again has d≥l. The ordinary step changes B's row by at most one, leaving A at least one row above B. On B's wall turn, d cannot decrease. If the straight route stays open, A can just advance. If that wall hits the straight route, A makes an ordinary lateral step to a neighboring file with a clear vertical route when one exists. B remained still, so the row gap stays at least two and d>l still holds for B's next turn. If neither such step is available, report the obstruction in the theorem. A laterally changes files at most once per attacking B wall. Between wall attacks A advances. B cannot reach a goal on any of these replies because it starts with d>l and l≥1.

## Entering the distance margin from the sparse cut

Number actions after the cut B1,A1,B2,A2, and so on.

| First B reply | A's preparation and entry into the distance argument |
|---|---|
| d(k+1) or e(k+2) | A can start the e-file sprint immediately. B needs at least n ordinary moves by the original cut or the extra row. |
| f(k+1) | A1 is H(f,k). B to move has distance at least k+2=n+1, since the nearest open crossing of gap k is at least two files away. A's e-file sprint remains open. |
| A wall leaving the e-file sprint open | A starts the sprint with d≥n. From e(k+1) B must make a lateral move to cross the original cut. |
| A wall hitting the e-file sprint | A1 is H(f,k). Handle B2 as described below and take one lateral step to begin the straight sprint in an adjacent file. |

In the last case, B2 can step north to e(k+2), step west to d(k+1), step east to f(k+1), or place a wall. All remain well below A. If B2 steps north then d≥k+3. If B2 places a wall, B remains on e(k+1) and d≥k+2. In either case A2 attempts the lateral step. A can find it precisely when there is an open edge to an adjacent file with a clear vertical route. After this step B faces d>n, and A has an open straight route, as required.

If B2 steps west, A2 is H(b,k). If B2 steps east, A2 is H(h,k). As in Stage 47, these moves leave a path for each pawn and make B's distance at least k+3. On B3 that distance drops by at most one, so immediately before the planned lateral step on A3 we still have d≥k+2. Take an available adjacent straight route, or report the obstruction. The distance proof applies after the step. The jump check in this preparation uses the initial gap of at least three. A1 is a wall following a B wall. The possible A2 extension follows a lateral B move. The only other nonadvancing A action is the initial lateral step, at which the gap can drop by at most one because of the preceding B move. Thus B cannot jump during preparation and the entry state has a row gap of at least two before B moves.

All preparations use a lower wall only before B has placed any wall below the upper strip. A1 with B1 at f(k+1) follows a pawn move. The lower moves after a wall B1 occur only when the B1 wall is a horizontal upper attack and, for the second lower move, B2 was a pawn move. This proves their legality by the same lower detours as Stage 47.

## Why an obstruction needs two upper walls

A remains in the upper strip from its starting position. No A wall hits the strip. If only one B wall affects the strip and it hits the current straight sprint, it must be horizontal and cover A's current file plus one adjacent file. The opposite adjacent file remains available, with the lateral edge and every northward edge on it open. A is still on e when the first such attack occurs because no earlier wall required a bypass. If the sole upper wall leaves the e-file sprint open, A never needs a lateral move. These arguments also apply before A2 or A3 in the preparation if B has so far placed only one upper wall.

With at most one upper wall, A makes at most n+3 actions including preparation and the one lateral step. Adding twice this count to the cut half-turn gives 23. With full stocks it makes at most n+2+10 actions because each lateral step is charged to a distinct B wall that interrupted the previous straight route. The delayed first lateral step is charged to B1. This gives half-turn 41. If the policy reaches an obstruction, it does so at one of these attempted lateral steps, before the bound.

## Geometry of a common second reply

Suppose B's first wall hitting the strip is H(d,r), and A has taken the east bypass onto file f. Suppose the next upper wall hits A's still-open vertical route in file f. Because the first two upper walls are horizontal, all lateral edges in the upper strip are open. The second upper wall can cause the obstruction on A's current row s only if it is of the form H(f,u) with u≥s and A has not yet crossed gap r, so s≤r. A second wall H(e,u) leaves the neighboring route in g open. A second wall H(f,u) leaves the neighboring route in e open if s>r. In either of those alternatives the prescribed sidestep works and the distance margin remains in force. The mirror statement after H(e,r) and a west bypass is H(c,u) with u≥s and s≤r.

For example, at the gap-2 seed let B1 be d3, A1 e7, B2 H(d,8), and A2 f7. A legal B3 reply H(f,8) leaves both neighboring files e and g blocked across gap 8. A needs two lateral steps at f7 before it can enter a file whose gap-8 crossing is open. This is an obstruction to the one-step policy and a concrete branch requiring a different continuation. By contrast H(f,6) is already behind A, and after the compatible H(e,7) the lateral step from f7 to g7 completes the compensation. This theorem leaves the full-stock outcomes open.

[Stage 47](47-sparse-low-cut-second-wall.md) · [Stage 48](48-fast-exit-classification.md)

