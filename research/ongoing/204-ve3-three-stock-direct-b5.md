# Stages 203–204. All twenty direct b5 arrivals with three B walls are A wins

Start at the V(e,3) predecessor after half-turn 43. After any of B's four immediate pawn replies, A plays the Stage 197 direct route and reaches b5 on 59 if B spends no wall through half-turn 60. The exact pawn projection of Stage 200 yields twenty possible B squares in the union of the four histories. At these b5 arrivals A is to move and the reserves are (3,3). A plays b6 and wins by half-turn 75 against every legal B continuation.

Stage 203 recomputes the full legal menu after A b6 at each square. Of the 1,591 reply instances, 579 match exact earlier children with the same pawn squares, turn, reserves and wall layout. The verifier replays the matching policies from those children. Another 991 instances have short checked finishes. These use ordinary routes or one checked A wall followed by such a route. A route is accepted only if the pawn envelope stays clear and if every possible wall cutting a remaining route edge would destroy a required route on the reference layout for that turn.

The remaining 21 replies consist of H(a,7) from each of the twenty squares and one pawn move from b4 to b5. After H(a,7), A takes c6. Every B reply to c6 has a checked finishing policy with the actual stocks. After B moves from b4 to b5, A plays b7. The H(a,7) and b6 replies to b7 require a further adaptive step, which Stage 204 verifies against all legal replies. Every resulting branch ends on row 9 by 75.

Stage 204 covers the zero-spend layer. Stage 202 covers every detour caused by immediate H(e,4) after A e5. The direct arrivals with one, two or three B walls already spent still require coverage outside the matches in Stage 200.

    $quoridorPy = 'python'
    & $quoridorPy -B '203-verify-ve3-three-stock-b6.py'
    & $quoridorPy -B '204-verify-ve3-three-stock-cut-repairs.py'

[Stage 203 reply audit and policies](203-ve3-three-stock-b6-audit.json) · [Stage 204 cut and contact repairs](204-ve3-three-stock-cut-repairs-check.json)
