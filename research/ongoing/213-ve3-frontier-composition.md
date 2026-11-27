# Stage 213. A wins the H(c,3) branch by playing V(e,3)

Replay the first 42 half-turns of the Stage 192 history. B has just played H(c,3), A is on d5, B is on g4, A to move, and the reserves are (4,3). In standard two-player 9×9 Quoridor, A can place V(e,3) and reach row 9 by half-turn 91 against every legal B continuation. The bound is 49 half-turns from the H(c,3) position.

The verifier replays V(e,3), then enumerates 76 legal wall replies and four legal pawn replies. The position reached by immediate V(d,4) uses Stage 192 and accounts for deadline 91. The other 75 wall replies use the protected b5 approach and one of its two continuations, including the three early-wall compositions in Stage 208. The verified wall-reply deadlines are 71 for one reply, 75 for 67, 79 for three, 83 for four, and 91 for one.

## Pawn-first replies and the stock layers at b5

After f4, g3, g5 or h4, A plays e5. If B immediately places H(e,4), A takes the Stage 202 detour and wins by 79. Otherwise the Stage 197 direct route reaches b5 by 59. A observes B's reserves after half-turn 60.

| B walls spent by 60 on the direct route | Covered continuation | Deadline |
| ---: | --- | ---: |
| 0 | A b6 and the twenty full-stock certificates of Stages 203–204 | 75 |
| 1 | A b6, then transfer the pawn replies or use the two-wall layout policies | 79 |
| 2 | A b6, then use the two-wall layout policies on a pawn reply, or a spent-wall policy | 87 |
| 3 | Stage 209's sixteen-node route tree from b5 | 73 |

Stage 209 constructs a reference-board envelope for B's pawn. It tracks the number of wall turns and allows all two-edge jump paths through A. The sets for zero, one, two and three wall turns contain 20, 19, 19 and 18 squares respectively. Neither b5 nor b6 is a projected B square. The sole geometrically available wall cutting b5–b6 is H(b,5). Its deletion destroys A's required route on the reference layout at b5. This persists under any further deletion. A can therefore play b6 in the live layers. Stage 210 shows that B cannot have jump contact on that reply. The ordinary pawn targets take the one-spend set into the zero-spend set and the two-spend set into the one-spend set.

With one wall spent during the approach, a B pawn reply after b6 equals the child of the verified stock-three policy that takes b6 followed by the earlier wall. A B placement instead leaves two added walls and one B wall live. With two walls spent during the approach, a B pawn reply reaches the same type of child. Stage 211 enumerates the full legal envelope at b6 with both added walls and one of the 19 projected B squares. It classifies all 52,826 positions, matching 50,182 to a verified child of a one-wall reference policy and 2,609 to other exact second-wall policies. Stage 212 closes the remaining 35 positions with independent all-reply policies of rank at most seven. If B places the final wall after b6, Stage 210 uses the sixteen-node spent-wall tree from b6. At leaves that need an adaptive pawn policy on an exact three-wall layout, a bounded pawn check certifies a win within 25 more half-turns. B has no walls left there, and A uses pawn moves.

The policy uses only the specified histories, exact-state matches, and finite route or ranked certificates. The root of this theorem is the exact position after H(c,3) on half-turn 42. The alternatives to H(c,3) at the half-turn-41 predecessor still require coverage.

## Reproduction

Run the component replays before using the composition check. Assertions must be enabled.

    $quoridorPy = 'python'
    foreach ($stage in 192, 193, 194, 195, 196, 197, 198, 202, 203, 204, 206, 207, 208, 209, 210, 211, 212, 213) {
        $script = Get-ChildItem -LiteralPath '../ongoing' -Filter "$stage-verify-*.py"
        if ($script.Count -ne 1) { throw "Expected one verifier for stage $stage" }
        & $quoridorPy -B $script.FullName
        if ($LASTEXITCODE -ne 0) { throw "Replay failed for stage $stage" }
    }

The Stage 192 note lists its earlier component replays. The Stage 208 composition uses the single-spend checks of Stages 200 and 205.

[Stage 192](192-d6-d5-east-composition.md) · [Stage 198 wall-first policies](198-ve3-two-entrance-finishes-check.json) · [Stage 209 all-spent check](209-ve3-all-spent-direct-check.json) · [Stage 210 final-wall check](210-ve3-two-spend-b6-check.json) · [Stage 211 pair audit](211-ve3-pair-coverage-check.json) · [Stage 212 residual policies](212-ve3-pair-residual-check.json) · [Stage 213 full composition](213-ve3-frontier-composition-check.json)
