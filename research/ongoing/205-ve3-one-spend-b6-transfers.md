# Stage 205. All pawn replies transfer in the unmatched one-spend layer

Use the direct b5 arrivals after one of B's four pawn replies to V(e,3) on half-turn 44. A has followed the direct Stage 197 path and B has spent exactly one wall W by half-turn 60. A has three walls, B has two, and A is to move. Stage 200 proves a win at 2,142 of the 5,644 labelled arrivals. At all 3,502 other arrivals A can play b6, and every B pawn reply then has a full-rule A winning continuation by half-turn 75.

For an actual B pawn reply ending at q, compare the exact child against the Stage 203–204 position with A at b5, B at q, the pre-W layout, and reserves (3,3). In that earlier policy A plays b6. B can play W. The checker enforces that the pawn squares, turn, full wall layout and both stocks are equal to those of the actual child. Conceptually, the actual order puts W before b6 and the final B pawn move after b6. The matching policy puts the pawn first and W after b6. Both end with A at b6 and B at q, with A to move on half-turn 63. The verifier checks all 10,802 actual B pawn replies, including any straight or diagonal jumps. Every one matches.

From each previously unmatched b5 arrival, the remaining obligation under the b6 strategy is to handle B placements after b6. Such a placement spends B's second wall and leaves one B wall live. The direct b5 arrivals where B spent two or three walls by half-turn 60 require separate entry checks.

    $quoridorPy = 'python'
    & $quoridorPy -B '205-verify-ve3-one-spend-b6-transfers.py'

[Exact transfer audit](205-ve3-one-spend-b6-transfers-check.json) · [Verifier](205-verify-ve3-one-spend-b6-transfers.py)
