# Stage 195. H(f,4) after V(e,3) is a full-rule A win

Start with the first 43 half-turns of the Stage 192 history, then play H(f,4) on half-turn 44. A is at d5 and moves next, B is at g4, and the stocks are (3,2). Under the standard wall and pawn rules, A can force arrival on row 9 by half-turn 75 against every continuation by B.

A uses the Stage 193 protected approach e5–e4–e3–d3–c3–b3–b4–b5 and reaches b5 by 59. Stage 194 projects B's pawn position after half-turn 60, including the turn immediately after A arrives. Then A proceeds according to the number of walls B has spent since H(f,4).

| B walls spent by 60 | Verified continuation | Finish by |
| --- | --- | ---: |
| 0 | For each of 18 possible B squares, use the verified b6 first move and exact continuation | 75 |
| 1 | Play b6. Transfer a B pawn reply to an exact earlier policy or use the verified last-wall routes | 75 |
| 2 | Use the Stage 194 route tree for the known wall layout and projected defender squares | 73 |

For the one-wall case, the verifier checks that every compatible wall cutting b5–b6 violates a required route on the reference layout for every eligible B square. It checks that B cannot occupy b6 or be adjacent to it when A arrives. Every B pawn reply is therefore an ordinary move, say to q. Let W be the earlier B wall. Compare the resulting state with the hypothetical zero-spend start at b5/q, followed by A b6 and B W. Both wall legality tests hold in the hypothetical history because they hold in the actual final state on the same layout. Both orders end with A at b6, B at q, A to move, stocks (3,1), and the same wall layout. The 18 zero-spend policies cover every projected q. The verifier checks 1,292 exact transfers. If B places a wall instead, the two spent walls can be accounted for by the last-wall route tree from b6, with a finish by 73.

The full policy includes the observed position and reserves at b5. The stated deadline is an upper bound for this policy. Immediate V(d,4) is already covered by Stage 192. At this predecessor the other 78 immediate replies still require full-rule continuation proofs.

    $quoridorPy = 'python'
    & $quoridorPy -B '193-verify-ve3-route-entrance.py'
    & $quoridorPy -B '194-verify-ve3-b5-exit.py'
    & $quoridorPy -B '195-verify-ve3-hf4-continuation.py'

[Exact history, policies and replay counts](195-ve3-hf4-continuation-check.json) · [Verifier](195-verify-ve3-hf4-continuation.py)
