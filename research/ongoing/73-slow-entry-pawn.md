# Pawn replies to H(f,2) in the five slow roof layouts

Use the Stage 56 history through half-turn 18, then A H(b,2), B H(b,8) or V(c,7) through V(f,7), and A H(f,2). The two pawns are on g7 and d3. B's three legal pawn replies on half-turn 22 are c3, d4 and e3. Take the strip to be rows 7–9 after H(b,8) and rows 6–9 after any of the four vertical walls.

**Theorem.** After any of these 15 layout-and-pawn replies, A wins by half-turn 43 with no more than three further walls, provided later B walls preserve the induced graph of the indicated strip. After e3 the deadline is half-turn 41 and A uses at most two further walls. All B pawn moves are allowed. There is no augmented-route or compatibility assumption beyond actual game legality.

A places V(a,3) on half-turn 23 in every case. The saved strategy specifies an immediate sprint, a final wall followed by a sprint, or a further preparation wall followed by at most one final wall. The last case explicitly branches on every allowed B reply before deciding on the final wall. There are at least seven A walls at half-turn 22, so the preparation fits the remaining stock.

The independent replay mode uses the Stage 72 continuation check. At each preparation checkpoint it checks the exact placement and reply set unless no more A walls are needed. At the final preparation wall it checks all possible model B pawn replies and a stay for any strip-preserving wall. The row gap excludes a jump at that reply. The graph used for the subsequent sprint retains all edges in the strip and may omit some actual edge deletions below it. Thus it preserves the prescribed A moves and includes every actual B reply, using the jump and stay overapproximation in Stage 72. A wins within eight further A moves. The first sprint action is no later than half-turn 29, or half-turn 27 after e3. This gives the displayed deadlines.

A bounded trial using the Stage 72 wall list could not cover H(g,3) after B e3 and A V(a,3). An individual check on the H(b,8) layout found one-wall continuations with H(h,2), V(e,3), and V(f,3) from that position. Adding these candidates suffices for the combined policy. The failed trial was not a proof against the original strategy class.

The replay reads the saved certificate with no search. It checks 15 entries; all 968 allowed immediate replies to V(a,3) (50 pawn moves and 918 walls); 29,653 exact intermediate replies; and 753,819 sprint records over 1,898 model instances. The count of 968 divides into 110 immediate sprints, 358 one-wall branches, and 500 branches with at most two additional walls. Counts include multiplicity across entries.

This removes the augmentation premise for every pawn reply to H(f,2) in the five slow entries, and Stage 72 does the same for V(h,2). Other half-turn 22 lower-wall replies still need coverage of arbitrary later lower walls. Any B wall changing the indicated strip remains outside this theorem.

[Stage 72](72-all-second-lower.md) · [Checker](73-verify-slow-entry-pawn.py) · [Saved certificate](73-slow-entry-pawn-certificate.json) · [Replay totals](73-slow-entry-pawn-check.json)
