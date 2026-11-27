# The first later lower wall after H(a,8)

Use the Stage 62 branch in which B plays H(a,8) on half-turn 20. A follows the published preparation until B places a wall or A starts the sprint.

**Theorem.** If B's first further wall is played during preparation and preserves the induced graph on rows 7–9, A has a continuation with the same half-turn 39 deadline. Further B walls must preserve the strip. During any remaining preparation, they must also satisfy the compatibility and augmented-route condition for the table then selected. If the first further wall comes in the sprint, preservation of the strip suffices. A uses at most four preparation walls after half-turn 20 across both parts of the policy.

The condition on later preparation walls uses the original table when the first placement preserves its augmentation. Otherwise the policy resets the model at the actual state following the first placement and selects the saved replacement table. The augmented-route condition asks for a path from g7 to row 9 and a path from every square in rows 1–6 to row 1 in the graph of all actual walls plus unused candidates.

## Coverage of the first wall

Before the first further B placement, B has only made pawn moves. Traverse the Stage 62 preparation table along ordinary B moves alone. The checked row gap makes these all the legal B pawn moves at preparation checkpoints. This reaches eight distinct pairs of installed-candidate mask and defender square at which A still places a wall. Immediately after each of those A walls the checker regenerates every lower B placement and verifies both route conditions. It counts 583 legal replies across the eight checkpoints.

For 544 replies, the original augmentation survives. Stage 62 already includes a stay reply after each candidate placement, so the original table handles each of these walls. In the other 39 cases there are replacement certificates, verified after putting the new B wall in the actual layout of the model. In 33 cases a subset of the unused original candidates suffices. Six cases use the candidate lists below. A mask is read immediately after the last A placement, with Stage 62 weights 1 for H(f,2), 2 for H(h,2), 4 for V(a,3), and 8 for H(c,6).

| Mask | B square | First further B wall | Replacement candidates |
|---|---|---|---|
| 1 | d3 | H(a,3) | H(h,2), H(c,6), H(a,1) |
| 1 | d3 | H(a,4) | H(h,2), H(c,6), H(a,1) |
| 1 | d3 | H(b,6) | H(h,2), V(a,3), H(c,5) |
| 1 | d3 | V(a,4) | H(h,2), H(c,6), V(a,2) |
| 1 | d3 | V(h,2) | V(a,3), H(c,6), H(h,1) |
| 5 | d4 | H(b,6) | H(h,2), H(c,5) |

The replay checks both model phases of every repair. It verifies legality of each candidate, all projected B replies, the final move to row 9, and that the sum of the prefix placements and the continuation budget stays within ten A actions. Projected sprint replies include every potential two-edge jump through A with open model edges and include a B stay. Continued compatibility and augmented routes discharge preparation-wall legality. Preservation of the strip suffices in the sprint by the Stage 62 projection proof. The replay checks 5,942 sprint nodes for the 39 repairs. The worst finishing half-turn is 39 and the worst total preparation is four A walls.

A second lower wall that invalidates the table currently selected remains an exit. An upper wall during preparation is also an exit. The theorem fixes the H(a,8) branch and the earlier Stage 56 history.

[Stage 62](62-occupancy-sprints.md) · [Checker](63-verify-first-preparation-wall.py) · [Certificates](63-first-preparation-wall-certificate.json) · [Replay totals](63-first-preparation-wall-check.json)
