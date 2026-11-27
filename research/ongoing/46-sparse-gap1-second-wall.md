# The sparse gap-1 exit forces a second B wall

Use the standard opening and the Stage 43 descent through A's first live cut. In the first six rounds A goes e2, e3, e4, e5, e6, e7. B replies e8, e7, e6, e4, e3, e2. A cuts with H(d,1) on half-turn 13. The only wall is H(d,1), the pawns are A=e7 and B=e2, the reserves are (9,10), and B is to move. The reflected cut H(e,1) gives the same result with the files reversed.

**Theorem.** From this exact exit, A can force either an A win by half-turn 23 or a second subsequent B wall before that win. In particular A wins in the full pawn rules if B is allowed at most one wall after the cut. At most two further A walls are used.

Write B1, A1, B2, A2 and so on for the turns after the cut. The only B1 pawn moves are to d2, f2 and e3. Any wall breaking A's two-step straight finish must be horizontal and affect gap 7 or 8 on file e. If one such wall has been placed and there are no other upper walls, A can finish from e7 in three ordinary steps by taking a lateral step to the unaffected side and moving up twice. From e8, with an attack at gap 8, A can finish in two steps in the same way.

## B starts with a pawn move

If B1 is d2 or e3, A1 is e8. B2 cannot reach row 1 because d2–d1 is closed, e3 is two rows up, and A is far away. If B2 does not close e8–e9, A wins at A2. If B2 closes it, B has used its wall. A takes the two-step finish, and B has only B3 before the finish. B remains on d2 or e3 at B3, so it cannot win on that action.

If B1 is f2, A1 places H(f,1), leaving B a static route via h2 and h1 and A the uncut upper route. A next aims for e8,e9. Gap 1 is now closed on d, e, f and g. B needs at least three ordinary moves from f2 to row 1. If B2 is a wall that cuts A's upper route, use the three-step finish from e7, with only B3 and B4 available to B. If B2 does not cut that route, A2 is e8. B3 cannot reach row 1 in the first two turns since H(f,1). If B3 does not cut e8–e9, A wins next. If B3 cuts it, A takes the two-step finish. B4 would be B's at most second pawn move since H(f,1), so it again cannot finish in time.

## B starts with a wall

If B1 leaves the straight route open, A plays e8 then e9. B2 is its sole move before A finishes and no B pawn move from e2 reaches row 1.

If B1 cuts the upper route, A1 places H(f,1). That wall and all later A walls in this branch are at gap 1, so they leave A's upper bypass open. If B2 is e3, A takes the three-step finish. B is at ordinary distance at least four from row 1, with only three turns before the finish. If B2 is d2, A2 plays H(b,1). The remaining crossings at gap 1 are on a, h and i. From d2 the nearest is a, at four moves including the descent. If B2 is f2, A2 plays H(h,1). The remaining crossings are on a, b and c, so B needs at least four moves from f2. In both cases A then takes its three-step finish before B can take a fourth step. Both extensions are compatible, and B's route can go laterally on row 2 to one of the remaining crossings. Thus both extensions obey the route rule. The latest finish in either case is A5, on half-turn 23.

## Jump exclusion

The A strategy only uses rows 7 through 9, plus the stated walls. Through B4, a B pawn starting at row 2 cannot start any action higher than row 5, provided its earlier moves were ordinary. It therefore cannot jump, inductively. The only branch that reaches B5 began with a B wall, so the same bound applies to B5. No B destination can reach row 7. This also ensures that all prescribed A steps have unoccupied destinations. When B uses a second wall the guarantee has reached its second-wall alternative.

The exact seed is the e7/e2 case of Stage 45. Its wall budget and the proof above give obligations on different sides of the cut. B has all ten walls at this seed and needs at least two more on some reply to this A strategy to avoid the bounded loss.

[Stage 44](44-first-live-cut-frontier.md) · [Stage 45](45-late-cut-tempo-and-upper-reply.md)

