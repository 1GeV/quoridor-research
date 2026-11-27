# Four-wall west-aisle preparation and the first later B wall

Use the exact Stage 56 history, H(b,2) on half-turn 19, and one of H(b,8), V(c,7), V(d,7), V(e,7), or V(f,7) on half-turn 20. The strip is rows 7–9 for H(b,8) and rows 6–9 for the four vertical replies.

**Theorem.** A can select continuations as follows under the condition that every subsequent B wall preserves the strip.

- Without a further B placement during preparation, A wins by half-turn 43 with at most four A walls. Strip-preserving B walls during the sprint are allowed.
- If the first further B placement during preparation is on half-turn 22, the Stage 67 continuation gives a win by half-turn 49.
- If that first placement comes later in preparation, A wins by half-turn 47.

In the last two cases, subsequent B walls during preparation must preserve the chosen table’s augmentation. That requires geometric compatibility and paths in the augmented layout from g7 to row 9 and from each square in rows 1–6 to row 1. The augmentation includes actual walls and all unused candidates. The compatibility and route requirements cease at sprint entry.

The base table uses the candidate order H(f,2), H(h,2), V(a,3), V(a,5). The two horizontal walls leave file a open across the row-2 gap. The vertical walls can delay approach to a3. The tables are checked by the Stage 62 projection. Each reaches a sprint in at most four preparation moves, and preparation plus sprint takes at most twelve A actions after half-turn 20. The first action is H(f,2) in all five entries, which permits the switch to Stage 67 if B immediately places a wall.

To cover a later first wall, the checker traverses all actual pawn replies up to every reached preparation checkpoint before B has placed a wall. It applies the A wall from the table and enumerates every legal strip-preserving B wall at that checkpoint. The base table covers a B stay whenever the wall preserves the original augmentation. For an augmentation break, consult the saved replacement based on the updated layout. Some walls cutting across the western aisle block V(a,3) or V(a,5). The replacements in these cases can substitute the floor barrier H(a,1), H(c,1), H(e,1), H(g,1), leaving file i open across the final row gap.

The replay checks 55 later preparation checkpoints and 3,262 possible first lower placements there, counting the five entry layouts separately. It verifies all 138 breaks with stored strategies. These repairs cover 76,793 sprint nodes. Each repair checks the remaining A stock, that every model move is legal, and that the countdown reaches a goal action for all projected B replies. It also counts the already spent A placements in the deadline. The worst finish for the later repairs is on half-turn 47.

A second further B placement that breaks the selected augmentation remains an exit. A B wall affecting the strip is also an exit. The theorem supplies first-wall coverage at every point in the base preparation. The standard entry remains open under unrestricted play.

[Stage 67](67-slow-entry-first-lower.md) · [Checker](68-verify-west-aisle-preparation.py) · [Certificate](68-west-aisle-preparation-certificate.json) · [Replay totals](68-west-aisle-preparation-check.json)
