# Race audit at the first two-wall obstruction

This audit follows the prescribed Stage 49 A policy after each of the two immediate sparse cuts. B may make every legal pawn move and place up to two legal walls that affect the upper strip. The audit stops at an A finish or at the first absence of a one-step lateral bypass. This is a check of a specified strategy. The board rules are shared with the Stage 12 checker.

The audit starts at the exact seeds in Stage 47. At B turns it asserts a row gap of at least two. It can therefore generate B's ordinary moves without missing a jump. It regenerates all geometrically compatible upper placements that preserve both static routes. It checks legality for each prescribed A wall, verifies the open edge and unoccupied destination of each A move, and asserts that B never finishes in the audited prefix. Each explored B state records both pawns, both wall lists, and the preparation phase. Deduplication uses this full state. The two seeds visit 2,005 and 17,010 B states.

| Seed | Enough distance and row separation | Reactive one-wall repair | No such reactive repair | Two-row gap |
|---|---:|---:|---:|---:|
| e7/e2, H(d,1) | 116 | 56 | 2 | 0 |
| e6/e3, H(d,2) | 316 | 146 | 12 | 84 |

The entries count transitions into obstructions after deduplicating their preceding B states. There are also 10,343 and 68,289 transitions into A wins. For a reactive repair, the audit checks a common two-step bypass and a legal placement for each possible B move that would tie the distance. The successful entries also meet the row hypotheses of Stage 52. Stage 55 deals with every deferred entry.

In one e7/e2 obstruction, A is on d8 while B is on b2. The crossings on b through g are closed by H(b,1), H(d,1), and H(f,1). A can take the lateral route via c8 and b8. If A starts by stepping to c8, B steps to a2. A cannot then close a2–a1, because its only closing slot H(a,1) overlaps H(b,1). This accounts for a genuine failure of the reactive test. Playing V(a,1) before the bypass instead forces B to reach a2 through row 3.

In one e6/e3 obstruction, A is on e8 and B is on f3. The upper walls are V(e,8) and H(d,8), and the only lower wall is H(d,2). If A starts the bypass and B moves to f2, a single wall closing f2–f1 still leaves a two-step finish via either e2 or g2. A can instead play H(f,2) before the bypass, when B is still at f3.

The prefix audit omits B walls outside the upper strip. Two upper placements already use all of a two-wall allowance. In full-stock lines, any lower wall played before the second upper wall makes that second upper placement at least the third B wall. Stage 55 explains when lower replies after the second upper remain covered.

[Audit program](54-audit-two-wall-obstructions.py) · [Audit results](54-two-wall-obstruction-audit.json) · [Stage 52](52-two-step-bypass.md) · [Stage 55](55-third-wall-forcing.md)

