# A delaying wall before the distance-six sprint

Follow the Stage 56 history through half-turn 18. During preparation, B answers H(b,2), H(f,2) and V(a,3) with d4, c4 and c5. A is now on g7 to move and B has an ordinary route of length six to row 1. A pawn move permits the H(b,8) counter-race described in the sprint note.

At half-turn 25, A places V(a,5). This makes B's ordinary route nine moves long. B now has four pawn replies and 102 legal wall replies. The saved certificate covers each reply. In every case A wins by half-turn 41 if later B walls preserve the induced graph of the strip selected for that reply. Eight A turns suffice from the position after B's reply.

| B's immediate reply | A's response | Strip | Finish by half-turn |
|---|---|---|---:|
| A pawn move or one of the 72 walls preserving the upper graph | Sprint | Rows 7–9 | 37 |
| H(a,8) | V(b,6), then sprint | Rows 7–9 | 39 |
| H(b,8) | Sprint | Rows 7–9 | 41 |
| V(c,7), V(d,7), V(e,7), V(f,7) | Sprint | Rows 6–9 | 41 |
| Any of the other 24 upper walls | Sprint | Rows 7–9 | 37 |

The 72 strip-preserving walls share one model. Each deletes edges outside the strip, so A keeps the model's prescribed pawn moves. The defender's projected replies include ordinary steps, every two-edge nonbacktracking jump through A along model edges, and a stay. This covers legal jumps and subsequent strip-preserving placements. The replay recomputes the complete legal B reply set, verifies the compensating wall when needed, and checks 5,688 sprint nodes. The first future wall that changes the chosen strip remains a proof obligation.

## A repair wall that stays legal under unseen placements

Track the induced graph of rows 6–9. If a candidate A wall only deletes edges in this strip and leaves its connected components unchanged, it preserves whole-board reachability. Every existing path can substitute a surviving strip path for a deleted edge. This remains true with arbitrary deletions outside the strip. Checking geometric compatibility against every wall that leaves the strip unchanged then guarantees that the candidate is legal whenever the visible wall list is compatible and A has a wall left.

Lean checks the graph implication for arbitrary graphs with a specified induced subgraph. The Python checker verifies the wall geometry, strip components, legal pawn actions, and finite deadlines on the concrete board. A repair consumes one A turn and uses one A wall. Each B wall that changes the strip consumes one B turn. The policy may extend its deadline by one upon observing that reply.

After V(a,5), all four immediate pawn replies and all 57 immediate walls preserving rows 6–9 admit a sprint that survives any one further strip-changing wall. The shared model considers 45 candidate attacks. It uses a dynamically chosen, route-preserving repair for H(a,8) when the pawn race needs another wall. The same policy search verifies 14 more first replies using rows 6–9 and three more, H(e,7), V(b,8), and V(e,8), using rows 5–9. This gives 78 of the 106 initial replies. From each of these 78 positions A wins in at most ten more turns if at most one subsequent B wall changes the selected strip. B can otherwise make arbitrary legal walls that preserve it. The other 28 initial replies have only the earlier no-further-strip-change certificate.

[Lean proof](parallel-strip-repair.lean) · [Lean output](parallel-strip-repair.log) · [One-attack checker](parallel-roof-one-more-wall.py) · [Replay totals](parallel-roof-one-more-wall-check.json)

[Checker](parallel-roof-preemptive-wall.py) · [Certificate](parallel-roof-preemptive-wall-certificate.json) · [Counter-race](parallel-roof-sprint-slack.md)
