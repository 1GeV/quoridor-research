# Stages 219–220. The two-spend pawn replies and eighteen exact wins

After the Stage 215 V(d,3) approach, let A be at c5, B at h8 or i7, and exactly two additional B walls be present. A has the turn with stocks (3,2). The verifier covers the entire compatible, route-legal envelope of 6,109 such positions.

For 6,091 positions it identifies an A action whose B pawn replies all transfer to existing wins. The action is b5 in 5,793 cases, c6 in 152, and H(a,8) in 146. For an actual pair W and U and B pawn destination q, the reference starts at c5/q on the one-wall layout with W, gives A the same action, and lets B place U. The verifier can choose either ordering. Both paths must agree on both pawn squares, turn, reserves and final layout. The first action of the one-wall reference must match the action selected for the actual two-wall state. The old f4 envelope from Stage 156 and the separate i8 certificates of Stages 217–218 supply the reference continuations.

Stage 220 covers the 18 remaining positions with explicit policies against every legal B action. They comprise nine two-wall layouts, each with both h8 and i7. A wins from these by half-turn 73 or earlier. For the other 6,091 positions, the obligations after B wall replies to the listed A move remain open. The two-spend layer is therefore still an intermediate obligation in the full g5 and h4 replies.

    $quoridorPy = 'python'
    & $quoridorPy -B '219-verify-d5-two-spend-pawn-transfer.py'
    & $quoridorPy -B '220-verify-d5-two-spend-exceptions.py'

[Pawn-reply transfer audit](219-d5-two-spend-pawn-transfer-check.json) · [Exact policies for all eighteen exceptions](220-d5-two-spend-exceptions-check.json)
