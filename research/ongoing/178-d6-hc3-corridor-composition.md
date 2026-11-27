# Stage 178. A full-rule win from the H(c,3) e5/g4 descendant

At half-turn 49 of the recorded standard-opening history, A is at e5, B at g4 with the turn, and the remaining wall stocks are (3,2). In this exact layout, A forces a win by half-turn 79. The strategy takes the protected ordinary route e4–e3–d3–c3–b3–b4–b5, arriving on half-turn 63. The number of walls B has used by half-turn 64 determines the continuation.

| Walls B spends from half-turn 50 through 64 | Policy | Deadline |
| --- | --- | ---: |
| 0 | Play b6. If B answers H(a,7), play c6 and branch again. | 79 |
| 1 | Play b6. Use the transposition after B moves its pawn or the ten-node route tree after B spends its last wall. | 79 |
| 2 | Use the Stage 176 route tree from b5. | 77 |

Stage 177 uses 19 projected B squares for the first row. Its replay checks 2,820 exact replies and 2,801 finishing routes. Each route accounts for future cuts and pawn occupancy. The H(a,7) response includes every legal reply to c6.

With one early wall W, the edge b5–b6 survives by route legality. At b6 the reference graph separates A from every B square in the one-wall layer, so each B pawn reply is ordinary. These replies land in the projected zero-wall layer. If B moves to q, the result is the same state as starting in the zero-wall layer at q, playing b6 and having B place W. Both states have stocks (3,1), A to move, and the same pawns and walls. The composition verifies 1,390 eligible wall/square matches. When B places its last wall at b6, the route tree reveals any hidden wall that cuts its current proposed route. Each reveal uses one of the two early walls. The ten checked nodes cover all compatible projections and give a deadline of 79.

The certified history reaches e5 along a specific line after the H(c,3) response to the early seam. The move-order obligations before e5 and the fixed standard opening remain open.

Replay in the delivery directory with Python assertions enabled.

    & 'python' -B '176-verify-d6-hc3-b5-corridor.py'
    & 'python' -B '177-verify-d6-hc3-zero-early-walls.py'
    & 'python' -B '178-verify-d6-hc3-corridor-composition.py'

[Exact opening history and composition](178-d6-hc3-corridor-composition-check.json) · [Composition verifier](178-verify-d6-hc3-corridor-composition.py) · [Zero-early-wall policy](177-d6-hc3-zero-early-walls-check.json)
