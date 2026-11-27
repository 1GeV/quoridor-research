# Stage 170. A wins the full d5/f4 continuation

On half-turn 41 of the recorded standard 9×9 history, A plays d5. B is at f4 with the turn and the players have (4,5) walls left. A can force arrival at row 9 by half-turn 91, within 50 half-turns from this position, against every legal B continuation under the full jump and wall rules.

B has four pawn moves and 91 wall moves. A responds to the pawn moves with c5 and wins by half-turn 61 by Stages 98 and 157–159. A responds to V(c,4) with V(d,3) and wins by half-turn 91 by Stage 156. A responds to each of the other 90 walls with c5. The legal B menu after c5 decomposes as follows.

| B's second action | Ordered continuations | Verified proof |
| --- | ---: | --- |
| Pawn move | 352 | Stage 160 transposes to the earlier pawn–wall history |
| V(c,4) | 85 | Stage 161 applies the delayed seam strategy |
| Any other wall | 7,780 | Stages 163–169 cover the 3,890 distinct resulting states |

For the last row the two orders of the wall placements have identical layouts, pawns, turn and reserves. The composition verifier reconstructs the complete menu and checks those state identities. It checks that the seven wall-pair certificate sets are disjoint and cover precisely the legal two-wall family. The constituent verifiers prove the continuations. The composition verifier checks their interface data and does not rerun those constituent proofs. The result's deadline includes the seam cases.

Run the composition replay from the delivery directory with assertions enabled.

    & 'python' -B '170-verify-d5-composition.py'

The earlier d6/g4 position after half-turn 39 is the next predecessor. B f4 followed by A d5 reaches this solved state. The other immediate actions at d6/g4 require coverage. The standard opening remains open.

[Composition verifier](170-verify-d5-composition.py) · [Exact history and action-to-certificate map](170-d5-composition-check.json) · [Seam composition](156-seam-full-coverage.md) · [Final pair replay](169-d5-adaptive-residual.md)
