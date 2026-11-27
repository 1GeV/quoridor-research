# Stage 174. Playing d5 before repairing the early seam

Use the d6/g4 position after half-turn 39 of the recorded standard-opening history. B plays V(c,4) on half-turn 40. A can play d5 on 41, leaving B at g4 with the turn and reserves (4,4). This move order gives the following complete partition of the 89 legal B replies on half-turn 42.

| B's reply | A's continuation | Checked bound |
| --- | --- | --- |
| V(d,3) | Start d4–d3–c3–c4–c5 with four A walls left | Arrival by 51 |
| 84 other replies listed in the data | V(d,3), then d4–d3–c3–c4–c5 | Arrival by 53 |
| H(c,3), H(d,3), H(d,4), V(d,4) | V(d,3) is unavailable | Open |

The proof of each arrival treats every legal later B wall and pawn move. Before each B turn, the checker tries each compatible wall that would cut any remaining edge on the reference board. If the wall already destroys a required route on that larger graph, it also destroys it following any prior deletions. Thus a first legal cut cannot occur. To check that A can take the prescribed ordinary steps, the verifier includes ordinary B moves, stays and all two-edge jump paths through A in the B envelope. It rules out occupancy of A's next destination and earlier B goal arrival.

The new move order covers the two replies H(c,5) and H(d,5) that block d6–d5 if A places V(d,3) first. After B f4 on half-turn 42, A's V(d,3) reaches the exact Stage 156 state and therefore wins by half-turn 91. The other arrival envelopes require their own continuation checks.

After H(c,3), the candidate V(e,3) followed by d4–e4 has a concrete obstruction. B can respond to V(e,3) with V(d,4), which closes d4–e4. The replay checks the exact wall history and the legality of A's d4 move. On every next B reply e4 is unavailable as a pawn destination from d4. A may choose other routes.

Run the saved replay with assertions enabled from the delivery directory.

    & 'python' -B '174-verify-d6-d5-first-seam.py'

[Verifier](174-verify-d6-d5-first-seam.py) · [Histories and arrival envelopes](174-d6-d5-first-seam-check.json)
