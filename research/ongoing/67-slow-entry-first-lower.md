# The first later lower wall in each eight-action branch

Use the Stage 56 history through half-turn 18 and H(b,2) on half-turn 19. Let B play H(b,8) or V(c,7) through V(f,7) on half-turn 20. A plays H(f,2) on half-turn 21. Use rows 7–9 for H(b,8) and rows 6–9 for one of the four vertical replies.

**Theorem.** Any half-turn 22 B wall preserving the indicated strip has a checked continuation for A with winning deadline half-turn 49. From half-turn 23 onward, B walls preserve the strip. During preparation, each B placement must also preserve compatibility and augmented routes for the selected continuation. Once the sprint starts, strip preservation suffices.

The augmentation consists of the exact walls plus every unused candidate. Compatibility, a g7 route to row 9, and a route to row 1 from every square in rows 1–6 guarantee legal preparation walls. These conditions also apply to a replacement that adds an A wall affecting the strip. Each B wall must preserve the strip as it exists immediately before that B wall.

The half-turn 22 checker enumerates 78 lower replies after H(b,8) and 62 after each vertical wall. Among these 326 replies, 216 preserve the original Stage 62 augmentation. The original strategy handles them by the model stay after H(f,2). It also covers all 15 immediate B pawn replies across the five entries.

For each of the other 110 wall replies, the certificate starts from the new exact layout. It provides a candidate set, an ordinary-move preparation with B stays, and a sprint strategy. Many replacements use H(h,2) to leave a single western crossing from row 3 to row 2, then V(a,3) and V(a,5) to delay the approach. When B's V(a,2) conflicts with V(a,3), use a shifted boundary with V(a,4) and V(a,6). Following B's V(h,2), a six-wall replacement uses H(h,1), H(f,1), H(d,1), H(b,1), V(a,3), and V(a,5). The checker verifies the stored table separately from candidate selection.

The sprint verification uses the actual B square and all projected B moves, including all two-edge nonbacktracking jumps through A and a stay. This permits a proof where a preliminary scalar lower bound on the B deadline is too small to infer victory. The generator tests finite ranks through nine. The replay checks every reachable rank node directly. Later deletions leave the chosen A sprint moves available, and the projected B moves retain every actual reply by the Stage 62 argument.

The replay checks 142,742 sprint nodes for the replacements. Each replacement uses at most the seven A walls still available and has total length at most 14 A turns measured from half-turn 22. The largest verified finish is therefore on half-turn 49. The branches reusing Stage 62 finish by half-turn 47.

A later augmentation break remains an exit in these five entries. So does a later B wall changing the required strip. The Stage 64–66 argument handles every later strip-preserving wall in the other 110 half-turn 20 entries.

[Stage 62](62-occupancy-sprints.md) · [Checker](67-verify-slow-entry-first-lower.py) · [Certificate](67-slow-entry-first-lower-certificate.json) · [Replay totals](67-slow-entry-first-lower-check.json)
