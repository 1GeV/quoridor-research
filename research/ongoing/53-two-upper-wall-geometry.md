# Two upper walls cannot block both two-step lateral routes

Use a Stage 47 seed and the A policy of Stage 49. Define the upper strip to start in A's initial row, either 6 or 7. A begins in file e. Its only lateral actions are immediate moves onto a file with its whole remaining vertical route open. The initial such move may be delayed during the lower-wall preparation. A's own walls leave the strip unchanged.

**Theorem.** At any Stage 49 obstruction with exactly two B walls affecting the strip, A has a two-edge lateral path to a file whose entire vertical route to row 9 is open. Each of the two lateral edges is open. The theorem allows any further walls outside the strip. It describes the graph at the obstruction, before any further move by B or A.

## Proof with A on file e

Because the e-file sprint is blocked, a horizontal upper wall W cuts some gap r in that sprint. Reflect the files if necessary so W is H(d,r), cutting the crossings on d and e. The neighboring route in f would be clear unless the other upper wall cuts a vertical edge on f above A or deletes the lateral edge from e to f in A's current row. This neighboring route is unavailable by the obstruction hypothesis.

If the other wall blocks the vertical route on f, it is horizontal and covers f and either e or g. Neither upper wall closes a c-file crossing or a lateral edge. Therefore A has the route across e→d→c in its current row, followed by the clear vertical steps in c.

If the other wall blocks the lateral edge from e to f, it is anchored along the e/f boundary. It leaves the e→d→c lateral edges and all vertical edges on c open. The same bypass works. The reflected case gives e→f→g.

## Proof with A off file e

Since every previous change of file began an open vertical route, each such change is charged to a distinct upper wall. With exactly two upper walls at the first obstruction and a cut occurring after the previous change of file, A changed file exactly once. Its cell lies in d or f. Reflect so it is in f. At that first lateral move the only upper wall was H(d,r), the wall that caused A to leave e.

The new wall must be horizontal and cut a vertical edge on f at or above A's current row. If it is H(e,u), file g has a clear vertical route and the lateral edge from f to g is open. Then there would be no obstruction. The new wall is therefore H(f,u). Both upper walls leave lateral edges open and neither covers file h. The bypass is f→g→h followed by the clear h-file ascent. The west analogue is d→c→b.

## Combining geometry and race time

The geometry supplies hypothesis 1 of Stage 52 at all first two-wall obstructions of Stage 49. It reduces a check there to the row gap and B's ordinary distance. In particular, if the gap is at least three and the distance has one extra turn beyond the strict Stage 49 margin, A can force a third upper wall or win using the two lateral steps. At the tight distance, a lower wall can still restore the margin by Stage 52. The results permit arbitrary lower wall stocks and require actual legal placements for any distance repair.

This is a geometric statement. Some tight-distance positions still require a different policy. In particular, a two-step path existing immediately after B places its wall does not settle the order of arrival when B advances during the bypass.

The independent geometry check covers 12,986 wall-pair and pawn-location cases, including 206 cases without a one-step route. [Checker](frontier-two-wall-geometry.py) · [Output](frontier-two-wall-geometry.json)

[Stage 49](49-full-stock-sidestep.md) · [Stage 52](52-two-step-bypass.md)

