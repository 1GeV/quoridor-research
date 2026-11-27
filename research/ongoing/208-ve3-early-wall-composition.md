# Stages 206–208. Three early cuts are A wins in full play

Start from the V(e,3) predecessor after half-turn 43, with A on d5, B on g4 and to move, and reserves (3,3). A wins under full rules after any of the following immediate placements by B.

| Immediate reply | Latest finish |
| --- | ---: |
| H(a,7) | 83 |
| V(b,5) | 83 |
| V(b,6) | 79 |

## Two remaining walls at b5

Stage 205 covers every pawn reply after A b6 at the previously unmatched one-spend b5 arrivals. Stage 206 checks second-wall replies at the three layouts above. All 1,394 second-wall children after V(b,5) have a verified policy. After V(b,6), the only gap is the H(a,7) reply when B is on b3. Stage 207 checks that exact position with A at b6, A to move, and reserves (3,1). A wins by 79.

For H(a,7) followed by another wall U, the preferred move from b6 is c6. If B then moves to q, the result equals the Stage 204 child starting at b6/q on the H(a,7) layout with two B walls, followed by A c6 and B U. The verifier matches the wall layout, both pawns, turn, and stocks in 3,992 cases. If B places the final wall instead, the child has two additions to the H(a,7) layout and no remaining B walls. The route tree at c6 covers these children by 73. V(b,5) and V(b,6) may obstruct c6. Their wall orders transfer to the earlier independently verified branches. This classifies all 1,375 second-wall children of early H(a,7).

## Composing to immediate H(a,7), V(b,5), and V(b,6)

Stage 208 starts with the b5 approach families from Stage 198. For zero further spends on the direct approach, all 19 possible B squares in each layout match the exact pawn-first arrivals that have now been completed. For one further spend, A b6 stays legal. Each B pawn reply matches an already verified second-wall child in the same layout. It checks 4,164, 4,222, and 4,222 such matches respectively. The final-wall alternatives and the two-spend arrivals use the route trees already checked in Stage 198. The H(e,4) detour also uses Stage 198. Thus each row covers every legal B continuation.

These compositions bring the V(e,3) predecessor to 33 verified immediate replies out of 80. The stock-three direct arrivals and the pawn-first detours are covered by Stages 202–204. The remaining direct arrival layers and wall-first layouts are still open.

    $quoridorPy = 'python'
    & $quoridorPy -B '206-verify-ve3-second-wall-replies.py'
    & $quoridorPy -B '207-verify-ve3-ha7-c6-transfer.py'
    & $quoridorPy -B '208-verify-ve3-early-wall-composition.py'

[Stage 206 second-wall policies](206-ve3-second-wall-replies-check.json) · [Stage 207 c6 proof and remaining exact policy](207-ve3-ha7-c6-transfer-check.json) · [Stage 208 composition](208-ve3-early-wall-composition-check.json)
