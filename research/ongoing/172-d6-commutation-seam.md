# Stage 172. Earlier d6 history transfers and the seam approach

The exact standard-opening prefix ends after half-turn 39 with A at d6, B at g4 and stocks (4,5). B has the turn and 95 legal actions. If B plays f4 immediately, A plays d5 and the full Stage 170 policy wins by half-turn 91.

Two further classes reach the same certified states at the same half-turns.

| Actual continuation from the d6 position | Reference continuation | Checked ordered histories |
| --- | --- | ---: |
| B W, A d5, B f4 | B f4, A d5, B W | 87 |
| B W, A d5, B W′, A c5, B f4 | B f4, A d5, B W, A c5, B W′ | 7,264 |

Here W and W′ denote walls. The second row starts with one of the first row's walls other than V(c,4). The verifier checks all these continuations and compares the complete states, including the wall layout and both stocks. In the first row H(c,5) and H(d,5) prevent d5. V(f,3) and V(f,4) prevent f4. In the second row a further 81 candidate histories prevent c5 and another 169 prevent f4. Each selected initial wall still has other B continuations.

If B starts with V(c,4), A has a different approach using V(d,3) immediately. This leaves A at d6, B at g4 and stocks (3,4) with B to act on half-turn 42. After 82 of its 84 legal replies, A can play d5 and force the rest of the ordinary path d4–d3–c3–c4–c5 by half-turn 53, against every subsequent legal B reply. The wall-cut test checks each remaining path edge on the reference layout. A legal future B wall in the actual graph must preserve both routes in the reference graph with that wall added, so every possible first cutter is detected by this test. The pawn envelope includes stays and every open two-edge path through A, which covers straight jumps and newly enabled diagonals. It excludes all target occupations and earlier B goal arrivals. After B f4 on half-turn 42, A d5 gives the exact Stage 156 seam and its full win. The other projected c5 arrivals need continuation coverage.

B H(c,5) and H(d,5) on half-turn 42 cut d6–d5. The exact continuation Vc4, Vd3, Hc5, e6, He5 is legal, and H(e,5) closes e6–e5. This refutes the fixed H(c,5) bypass through e6–e5. The d6/g4 outcome and the fixed empty-board opening remain open.

Run the two replays from the delivery directory with assertions enabled.

    & 'python' -B '171-verify-d6-first-replies.py'
    & 'python' -B '172-verify-d6-commutation-seam.py'

The bounded Stage 171 discovery tested g3, g5, h4 and the six original route-cut walls. Those tests returned unknown for all nine within the fixed cap.

[Stage 171 replay](171-verify-d6-first-replies.py) · [Stage 172 replay](172-verify-d6-commutation-seam.py) · [Exact histories, state transfers and approach envelopes](172-d6-commutation-seam-check.json)
