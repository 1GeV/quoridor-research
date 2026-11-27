# Shared eight-action sprints after the last preparation wall

Use the exact Stage 56 history through half-turn 18, followed by A H(b,2), B H(b,8) or V(c,7) through V(f,7), and A H(f,2). A is at g7 and B at d3. The strip is rows 7–9 in the horizontal case and rows 6–9 otherwise.

**Theorem.** In each of the five layouts, after any of the eight B walls on half-turn 22 in the table below, A wins by half-turn 39 if all later B walls preserve the induced strip. No other condition on later walls, pawn moves, or available B stock is needed. A uses one further wall, on half-turn 23, then pawn moves only.

| B wall on 22 | A wall on 23 |
|---|---|
| H(h,2) or V(d,3), V(e,3), V(f,3), V(g,3) | V(a,3) |
| V(a,3), V(b,3), V(c,3) | H(h,2) |

## Independent obligations

1. **Geometry.** Reopen all edges not internal to the strip. Keep both pawn cells. A must remain in the strip. B can stay, make any open ordinary move, or take any nonbacktracking two-edge path through A, even when the full jump rule would forbid that particular landing. B's goal is not terminal in this model. For each layout, the saved table gives a decreasing eight-action rank for A from g7 against all B starts except g7 and, in the vertical layouts, g6. To verify, check each A action with the ordinary, straight and diagonal rules and all projected B replies against the counter. An A move landing inside the strip only uses strip edges, including the straight-jump availability test: if the straight landing is outside the strip, the model can forbid a diagonal that the real game allows, but never grants a diagonal on account of an extra deletion outside the strip. Therefore each selected action is legal in the actual graph. All actual B replies occur in the overapproximation.
2. **Timing.** In each exact post-23 layout, form the graph of ordinary edges plus every open two-edge shortcut whose middle square is in the strip. A B jump during the sprint has A as its middle square and is an edge of this graph; later deletions cannot add edges to it. A wall turn is a stay. The checker verifies both placements and uses B's possible half-turn-24 ordinary replies and its stationary square as the sprint starts. The row gap before 24 precludes a jump. All starts are in the geometry tables and their minimum shortcut distance to row 1 is eight, for each of the 40 preparations. A moves first in the sprint and B gets at most seven actions before A's eighth. This rules out the terminal event that the geometry tables omit. A's eighth action from half-turn 25 occurs on half-turn 39.

The verifier replays the five saved geometry tables without solving for actions. It checks 4,711 records and 40 exact preparation pairs. The optional generator is separate from that replay. Combined with Stages 72–73, 45 of the 326 legal strip-preserving half-turn-22 wall replies now need no later augmentation condition; the other 281 wall replies are not decided by these certificates. Later strip-changing walls are still outside this theorem.

[Replay and optional generator](74-verify-shared-roof-sprints.py) · [Five sprint tables](74-shared-roof-sprints-certificate.json) · [Replay totals and clocks](74-shared-roof-sprints-check.json)

