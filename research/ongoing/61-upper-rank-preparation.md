# Uniform six-action sprints after 25 first upper replies

Use the Stage 56 history to half-turn 18. A then places H(b,2) on half-turn 19. Let B place a legal wall on half-turn 20 that deletes an edge with both ends in rows 7 through 9. There are 31 such replies. The pawns at this entry are g7 and d3.

**Theorem.** For 25 of the replies, the published table gives A a win by half-turn 37 under the following conditions.

1. Every further B wall preserves the induced graph on rows 7 through 9.
2. During preparation, all actual walls together with the unused candidates are geometrically compatible. In the augmented graph g7 reaches row 9 and every square in rows 1 through 6 reaches row 1.

A uses at most three more walls. The second condition ends when the sprint starts. The six replies outside this certificate are H(a,8), H(b,8), V(c,7), V(d,7), V(e,7), and V(f,7).

## Rank proof

Let the board model include the walls through half-turn 20. Give row 9 rank zero. At step k, rank an as yet unranked square in row 7 or 8 if for every distinct B square, including squares outside the upper strip, A has a legal pawn move to a square ranked below k. Test each step simultaneously. The checker records the entire resulting map for each reply. The rank of g7 is six in 25 cases and eight after H(b,8). The other five cases have no finite rank under this recurrence.

For a move between two upper squares, every traversed edge is upper. A jump through a row-6 intermediate would start on row 7 and could only land in row 6 or row 5, since a jump does not go back to its starting square. For a diagonal landing in the upper strip the unavailable straight continuation can be outside the strip. Edge deletion keeps it unavailable. Thus every rank-decreasing move found in the model remains available for the same A and B positions after any added wall preserving the upper graph. In particular, the proof permits deletion of the row-6 to row-7 approach edges. The B occupancy is tested afresh each turn.

Take the first sprint turn at ordinary distance at least six for B. A needs at most six moves. B has at most five replies before the finish. With no jumps, the initial ordinary distance and edge monotonicity rule out a B finish. Otherwise take B's last jump before its proposed finish. Its landing is at row 6 or higher, since it crosses A in row 7 or higher. After that jump B needs at least five more ordinary moves. This requires at least six B replies, which rules out a finish.

## Preparation and verification

Use the generated table for the actual half-turn 20 wall. Its candidate set, in mask order, is H(f,2), H(h,2), V(a,3). Tables are keyed by the subset of A candidates already placed and the current B square. The checker runs the Stage 59 table construction and Stage 57 table traversal on this new layout. It checks augmented routes for the half-turn 20 layout for all 25 replies. In particular, testing southern reachability only on rows 1 through 6 allows three cases where roof walls already separate unused goal-only cells from the south.

For the actual continuation, the augmented-route hypothesis guarantees the legality of the chosen wall by inclusion. The model checks the row gap before every B preparation reply and enumerates all ordinary neighbors plus a stay. The row gap rules out B jumps. Actual ordinary replies form a subset of model replies, and a B wall is a stay. Model distance at least six implies actual distance at least six. The tables use at most three A actions before the at most six-action sprint. Starting after half-turn 20 gives half-turn 37.

This checks all first upper replies for the rank test and covers 25 by the stated conditional policy. Later B walls changing the upper graph or breaking the augmentation during preparation still require continuations. Failure of the rank test alone gives no outcome for the separated cells or for the game.

[Checker](61-verify-upper-ranks.py) · [Ranks and preparation tables](61-upper-ranks-check.json)
