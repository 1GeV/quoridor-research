# All first lower and pawn replies against later lower walls

Use the exact Stage 56 history through half-turn 18 and A's H(b,2) on half-turn 19. Consider any B pawn move or any B wall preserving the induced graph on rows 7–9 on half-turn 20.

**Theorem.** A wins by half-turn 39 whenever all subsequent B walls preserve that induced graph. A uses at most four further walls.

There are 84 half-turn 20 entries. The 81 walls retain the open route of the Stage 56 sprint in the upper strip. The other three entries are B's pawn moves to c3, d4 and e3. A's first preparation wall is H(f,2) in 81 entries. If B has already placed H(f,2), A uses H(h,2). If B has placed H(g,2) or V(f,2), A uses V(d,3).

The first preparation wall is legal by the exact layout and pawn checks. The certificate then splits on every legal B reply preserving the strip. It uses the Stage 65 criterion from each resulting layout. Each subsequent A preparation wall raises the B distance at the current B square to at least six. B can reply with any strip-preserving wall and A starts its six-action sprint. The checker explores all pawn replies and validates each prescribed wall and each sprint entry. The bound of four preparation actions includes the first preparation wall. A and B are separated by at least two rows at each preparation decision before a B reply. The gap excludes jumps.

The replay checks 6,276 legal lower-wall replies and 246 pawn replies to the first preparation wall over the 84 entries. It verifies ordinary distance at 9,586 sprint entries triggered by wall replies and 24,877 entries at leaves of the pawn continuation tables, with multiplicity. This replaces the augmented-route requirement of Stage 60 for the stated entry class and deadline.

Combining Stages 64–66, 110 of the 115 replies to H(b,2) have continuations by half-turn 39 against arbitrary later walls preserving rows 7–9. The five other replies are H(b,8) and V(c,7) through V(f,7), which have the conditional Stage 62 certificates. Later walls changing the applicable strip remain open.

[Stage 65](65-rank-six-preparation.md) · [Checker](66-verify-rank-six-lower-entry.py) · [Certificate](66-rank-six-lower-entry-certificate.json) · [Replay totals](66-rank-six-lower-entry-check.json)
