# Stages 233–244. Eighty-six of the 89 replies to d5 have verified A wins

Use the first 41 half-turns of the Stage 192 history. The board has A on d5, B on g4, stocks (4,4), and B to move. Under standard 9×9 Quoridor rules, A wins by half-turn 91 after every immediate B reply except the three still open, H(d,3), H(d,4), and V(d,4).

## Completion of the pawn-first arrivals

After any of f4, g3, g5, or h4, A places V(d,3) and follows the protected route d4–d3–c3–c4–c5. A arrives at c5 by 53. The remaining stocks and the defender's square after 54 select the continuation.

The widening beyond the Stage 156 f4 position requires five live square-and-stock combinations at two or three spends, plus i8 with one spend. Stages 216–218 cover the one-spend layer. Stages 227–232 cover the three-spend layer. Stages 219–220 handle all B pawn replies and 18 full-rule exceptions at the two-spend c5 arrivals with B at h8 or i7.

For the remaining two-spend arrivals, Stage 238 enumerates all B wall replies after A's selected b5, c6 or H(a,8). The 442,612 ordered reply instances give 158,858 distinct children. At 142,375 of them, A can step back to c5. B's pawn is too far away to affect that step. If B replies with a pawn move, the result has B on g8, h7, i6 or i8 with one wall left. The first three squares use Stage 232. The i8 branch uses Stages 235–237, covering all 73,976 legal layouts and finishing by 83 when counted from a half-turn-54 arrival. Here that arrival occurs on 58, so the shifted bound is 87. If B spends the final wall after the retreat, Stage 234's 51-node tree certifies a win by 81.

Of the 16,483 nonretreat children, Stage 239 covers 148 exact c6 positions. Stage 240 covers 14,247 children with routes checked on references containing the initial blocker. Stage 241 keeps one more wall in the reference and covers 2,082 further children. Stage 242 checks all legal B continuations from the final six b5 positions. The master pawn-layer composition, Stage 243, yields the bounds below.

| Added B walls at c5 | Finish bound for the squares outside the f4 envelope |
| ---: | ---: |
| 1 | 77 |
| 2 | 87 |
| 3 | 83 |
| 4 | 77 |

## Wall-first transfer

After a still-uncertified first reply W for which V(d,3) is legal, A places V(d,3) and follows the same route. Stage 244 independently checks all six B turns from the repair to the c5 decision at half-turn 54. Its reference includes W. The pawn envelope maintains separation from A, so all B pawn moves are ordinary. At every turn it checks every compatible wall that cuts an unused A edge and proves that such a wall would destroy a required route. These cut tests remain valid under further deletions.

Let k be the total number of B walls spent since the half-turn-41 position, including W. Then 1 ≤ k ≤ 4. Among the six B turns after repair exactly k−1 were wall turns, leaving 7−k ordinary pawn steps from g4. In the reference with W erased, the first step is one of f4, g3, g5 or h4. The remaining 6−k steps put B in the corresponding pawn-first envelope from Stage 215. At c5, A has three walls, B has 4−k, and the complete layout satisfies the matching continuation's stated compatibility and route assumptions. The proof rotates the first step only in the endpoint walk on the reference graph. The actual timing and legality of W in the pawn-first history are immaterial to these envelope theorems.

The verifier checks this inclusion for all 79 newly closed W. Along with seven earlier wins, this leaves only H(d,3), H(d,4), and V(d,4). The standard empty-board position remains open.

## Reproduction

Run the component replays with assertions enabled. The earlier Stage 215 and Stage 232 notes give the dependencies for their completed envelopes.

    $quoridorPy = 'python'
    foreach ($stage in 234, 235, 236, 237, 238, 239, 240, 241, 242, 243, 244) {
        $script = Get-ChildItem -LiteralPath '../ongoing' -Filter "$stage-verify-*.py"
        if ($script.Count -ne 1) { throw "Expected one verifier for stage $stage" }
        & $quoridorPy -B $script.FullName
        if ($LASTEXITCODE -ne 0) { throw "Replay failed for stage $stage" }
    }

[Three-spend theorem](232-d5-far-three-spend-complete.md) · [Retreat and remaining children](238-d5-two-spend-wall-exits-check.json) · [Pawn-first composition](243-d5-pawn-replies-complete-check.json) · [Wall-first transfer and exact unresolved menu](244-d5-wall-first-stock-transfer-check.json)
