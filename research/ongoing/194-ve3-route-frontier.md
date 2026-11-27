# Stages 193–194. The immediate B reply frontier after V(e,3)

The position is the first 43 half-turns of the Stage 192 history. A has just placed V(e,3). A is on d5, B is on g4 and has the turn, and the reserves are (3,3). The checker enumerates all 80 legal B actions. Immediate V(d,4) is an A win by half-turn 91 under Stage 192. There are four alternative pawn replies and 75 alternative wall replies.

## Delaying V(d,4) by one turn

For 75 of the 79 alternative replies `r`, B can play `r, d6, Vd4` over the next three half-turns and the resulting position equals `Vd4, d6, r`. A plays d6 in both orders. The verifier replays each action with both route tests and checks equality of both pawn squares, side to move, both stocks, and the complete wall layout. A therefore has the Stage 192 continuation whenever B chooses the delayed V(d,4) in one of these histories. The four excluded first replies are H(c,5), H(d,5), H(e,4), and V(d,5). For every initial reply included in the equivalence, the other B responses to A's d6 retain their own proof obligations.

## Two exact route obstructions and five protected approaches

After each B pawn reply f4, g3, g5 or h4, the following two legal two-ply extensions are available.

| A's first step | B's wall | A's planned next step is unavailable |
| --- | --- | --- |
| e5 | H(e,4) | e5–e4 |
| d4 | V(d,4) | d4–e4 |

The second cut exploits a turn-order difference. Stage 192 begins with A on d5 after V(d,4), while V(d,4) here arrives with A already on d4.

Five immediate wall replies admit a protected route to b5 against all remaining B moves. For H(c,5), H(d,5), H(e,4), or V(d,5), play d4–e4. For H(f,4), play e5–e4. Both entrances continue e3–d3–c3–b3–b4–b5 and arrive on half-turn 59. At every B turn the verifier includes pawn stays, ordinary steps, and all reference-board two-edge paths through A. It checks that the next A square is unoccupied and that B has no earlier goal arrival. Every compatible wall that could delete a future route edge fails a required route test for A or for every projected B square. Later deletions preserve that failure. The checked positive results are independent of which walls B spends en route. The other route-test failures can involve projected squares and leave the corresponding adaptive continuations open.

Stage 194 projects the B turn on half-turn 60 as well. If B spends both remaining walls by then, there is a checked A win by half-turn 73 for each of these five replies. The verifier tracks the walls that delete proposed sprint edges. Within the reference graph for a tracked subset, an eligible finish route avoids every projected defender occupancy and precedes all B goal arrivals. If a remaining hidden wall deletes an edge of that route, the wall is legal at the current projected position after removing the other hidden walls, so the verifier includes the wall among the route's cutters and follows the corresponding child. The child increases the tracked subset. At most two walls can be tracked and a wall-free sprint then finishes. Only the spent-two layer has this certificate. The live-stock layers remain the immediate finishing obligation.

    $quoridorPy = 'python'
    & $quoridorPy -B '193-verify-ve3-route-entrance.py'
    & $quoridorPy -B '194-verify-ve3-b5-exit.py'

[Stage 193 exact histories and tests](193-ve3-route-entrance-check.json) · [Stage 194 projected defender sets and route trees](194-ve3-b5-exit-check.json)
