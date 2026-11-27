# Every first lower placement admits a replacement preparation

Use the exact Stage 56 state following the third roof wall H(h,8). After A plays H(b,2) on half-turn 19, let B play any legal wall which leaves the induced graph in rows 7–9 unchanged.

**Theorem.** A can select a preparation table for each such reply. It wins by half-turn 45 if each subsequent B wall during preparation preserves the upper graph and satisfies the chosen table's compatibility and augmented-route condition. Once the sprint starts, preservation of the upper graph suffices. A uses at most six more walls measured from half-turn 20.

The augmentation includes the actual walls and every unused candidate of the selected table. Require geometric compatibility, a route from g7 to row 9, and a route from every square to row 1. These premises allow the augmented graph to have more than one connected component. A component containing row 1 is sufficient for B. The fixed upper sprint keeps A's route open. The route hypotheses imply the legality of each prescribed candidate by edge inclusion. Placing the candidate leaves the augmentation unchanged.

In the fixed model for a table, include only the installed walls when the table is chosen and the A candidates that have already been used. Verify every ordinary B reply and the option of staying. The row-gap test excludes a jump in the actual layout, and its ordinary moves form a subset of the model's moves. The actual ordinary distance is at least the model distance. Therefore the verified transition structure lifts to the actual play until the six-step sprint becomes available. An earlier actual distance of six also lets A start that sprint while the upper graph remains fixed.

Stage 59 checks 63 first replies with the original candidate table and 10 with replacements under the stronger connected-augmentation test. Of the remaining eight replies, V(a,1), V(c,1), V(e,1), V(f,1), V(g,1), and V(h,1) preserve the original table under the augmented-route condition. For the last two, use the following candidate sets. The listed order fixes the weights in the published tables, beginning at one and doubling.

| B's first lower reply | Candidate walls |
|---|---|
| H(a,3) | H(a,1), H(c,1), H(e,1), H(g,1), H(f,2), H(h,2) |
| H(g,2) | V(a,1), V(a,3), H(b,1), H(d,1), H(f,1), H(h,1) |

The verifier confirms that all 81 first lower replies have a table, 69 through the original table and 12 through replacements. For the final two it checks the weaker augmented routes directly by graph traversal from the southern row and from g7. It then verifies the complete table for each reply. Six possible preparation turns and six sprint turns after half-turn 20 give the stated deadline.

The remaining full-stock obligations include B changing the upper graph on its first reply, or a later B wall invalidating the chosen table. A completion requires a policy for those replies too.

[Stage 59](59-first-lower-reply-coverage.md) · [Checker](60-verify-all-initial-lower-replies.py) · [Table and counts](60-all-initial-lower-replies-check.json)

