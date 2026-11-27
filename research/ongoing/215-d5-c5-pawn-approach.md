# Stage 215. The g3 reply and the widened spent-wall seam

At the d5/g4 position after half-turn 41 of the Stage 192 history, B may move to g3, g5 or h4. For each of these three replies, A places V(d,3) on half-turn 43. A reaches c5 with the protected ordinary route d4–d3–c3–c4–c5 by half-turn 53. There are six B turns from the repair through half-turn 54. A observes the number of B walls spent and the actual layout at c5 with A to move.

The checker verifies all six turns on the common reference graph after V(d,3). At every B turn, the projected squares are disjoint from A and A's neighbors, so B's actual pawn moves are ordinary. A wall turn is a stay in the projection. Wall placement only deletes edges, and the wall cut tests ensure none of the required A edges can be deleted legally. The reference projection at B's last reply excludes goal arrival.

## Exact differences from the Stage 156 envelope

| First pawn reply | 0 wall turns | 1 wall turn | 2 wall turns | 3 wall turns | 4 wall turns |
| --- | --- | --- | --- | --- | --- |
| g3 | ∅ | ∅ | ∅ | ∅ | i3 |
| g5 | ∅ | i8 | h8, i7 | g8, h7, i6 | g7, h6, i5 |
| h4 | ∅ | i8 | h8, i7 | h7, i6 | h6, i3, i5 |

Each entry lists the projected B squares outside the f4 layer with the same wall count. The layouts and reserves at c5 meet the Stage 156 hypotheses. For any position with its B square inside the f4 envelope, use the corresponding verified Stage 156 continuation. This covers the zero-spend layer for all three replies and the first four layers for g3.

The Stage 150 route tree also verifies all four-spend arrivals for the wider union, ending by half-turn 77. It tracks at most four actual hidden placements that cut candidate routes. If the exact full layout needs a pawn policy, the checker verifies a 23-half-turn bound from c5 for every projected B square with a legal route. The replay uses 51 reference nodes.

Therefore **g3 is a full-rule A win by half-turn 91**. The g5 and h4 replies still require the six listed extra square-and-stock combinations across the compatible wall layouts. Five of the 89 legal immediate replies to d5 are now closed.

    & 'python' -B '215-verify-d5-c5-pawn-approach.py'

[Projection and spent-wall policies](215-d5-c5-pawn-approach-check.json) · [Stage 156 continuation](156-seam-full-coverage.md)
