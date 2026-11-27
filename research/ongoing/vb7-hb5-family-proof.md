# Why Hb5 transfers across the Vg3 wall family

From the 76 saved Vg3-plus-wall positions, A can start with Hb5 and force a win within 15 plies in 70. The two B placements may occur in either order, with A:c7 between them. At entry A is on c7, B is on h4, A moves, and stocks are (4,3). This gives 140 ordered histories. The saved witnesses used Hb5 in 67 positions. The same route argument also covers Hb3, Hc4 and Vc5 as earlier walls.

## The policy

Every route starts c7–c6–b6. The only walls that could close c6–b6 are Vb5 and Vb6. Hb5 crosses the first, and the existing Vb7 overlaps the second. This permanently protects the turn west at c6.

| B's reply immediately after Hb5 | A's next guard | Route from b6 |
| --- | --- | --- |
| Any legal reply except the four below | Va7 | a6–a7–a8–a9 |
| Va5 | None | b7–a7–a8–a9 |
| Va6 | Vc5 | b7–b8–a8–a9 |
| Va7 | None | a6–a7–a8–a9 |
| Va8 | Vc5 | a6–a7–a8–a9 |

When the guard already stands, A takes the first pawn step immediately. The bounds from the initial A turn are 13 plies with no additional guard and 15 with one. In particular A uses at most two walls including Hb5.

## Transfer criterion and proof

Fix one row and, for a pawn reply, the actual B destination. Form a reference graph with the prefix walls, Vg3, Hb5, any special reply wall in the table, and the prescribed guard. Omit the earlier variable wall and omit an ordinary B wall reply. Restoring those walls only deletes edges.

1. Check that Hb5 is legal in the actual position. For each possible reply, check that the actual board leaves all six prescribed edges open. If A must place a guard, require placement compatibility and a surviving B path to row 1 after placement. The prescribed route itself is A's path to row 9. The actual stocks suffice.
2. In the reference graph, start the set of possible B cells at its known position. At each B turn include a stay, every open ordinary step, and, on contact, every open second edge out of A except a return to B's starting cell. This contains every actual move, including a diagonal newly enabled by a deleted straight-jump edge. Before each A step verify that B has neither reached row 1 nor occupied A's destination. This justifies each ordinary A step. If the guard already stands, the initial projected B stay covers the skipped guard-and-reply pair.
3. At **each B turn**, test every compatible wall cutting **any remaining route edge**. In the reference graph with that wall added, require either that A's current cell cannot reach row 9, or that none of the current possible B cells can reach row 1. Such a wall is illegal on the actual board too. All earlier walls can only shrink the two goal components and the set of compatible placements. A B wall outside the remaining route is covered by the projected stay. Induction therefore preserves the open suffix until A reaches a9.

For a suffix of length k, the remaining bound is 2k−1 from A's turn and 2k from B's turn. It decreases at every actual ply. Six edges give 11 plies when A walks immediately. Adding Hb5 and its reply gives 13, with two more plies available for a guard and its reply.

The checker verifies the suffix and pawn conditions eight times on the reference graphs. The default row needs separate B starts at h4, h3, h5 and i4. Each special row starts B at h4. For the prefix checks it covers 82 possible reply labels once on the board without the variable wall. There is no pawn contact at this reply, so extra walls only remove candidate replies. A static goal-path witness settles guard legality whenever the earlier wall misses it. If it intersects the witness the checker tests connectivity directly. It also replays the given prefix and both placement orders, and compares the saved Hb5 continuations with the table. These are bounded graph checks on 81 cells.

## Six exceptions to this policy

| Earlier wall paired with Vg3 | Witness to the obstruction |
| --- | --- |
| Hc5 | Overlaps Hb5. |
| Vb5 | Crosses Hb5. |
| Va6 | After B:h3 the default route needs b6–a6, which Va6 cuts. |
| Va8 | After B:h3 the prescribed Va7 overlaps Va8. |
| Vc3 | B:Va6 is legal, but the prescribed Vc5 then disconnects B from row 1. |
| Vc4 | After B:Va6 the prescribed Vc5 overlaps Vc4. |

The first two exclude Hb5 itself. For the other four the obstruction is specific to this policy. The saved witnesses use alternative winning preparations in all six families. The calculation concerns only the specified funnel and the 76 listed earlier-wall pairs.

## Reproduction

From this directory run `python -B vb7-hb5-family-check.py`. Its standard output is recorded in `vb7-hb5-family-result.json`. It reads the two `frontier-vb7-c7-two-wall-adaptive-Vg3-*-check.json` witnesses and uses the coordinate, move, and connectivity functions from the existing local rules verifier.

