# Stage 93 — Full-rule win before B's reply to b6

In the V(c,8) history from the standard opening, A has just played b6 on half-turn 47. B is at c4 with five walls, and A has four walls. A forces a win within 16 half-turns from B's turn. The complete proof covers all 95 legal B replies. Stage 92 covers 93. The last two require different A starts.

| B's reply | A's policy | Bound from A's reply turn |
|---|---|---:|
| H(a,7) | c6, then a verified short finish selected after B's next move | 11 |
| V(b,6) | V(a,7), then b7, b8, b9 | 7 |

After H(a,7) and A c6, one-wall or pawn-only route policies cover 90 of 91 immediate B replies. After the remaining c5 reply, A c7 reaches the same state as the already verified history fragment c5, b7, H(a,7), c7. The replay compares the full state, including inventories, before reusing its continuation.

After V(b,6), the repair V(a,7) is legal and preserves the path b6–b7–b8–b9. The only wall slots that can cut an edge of that route are H(a,6), H(b,6), H(a,7), H(b,7), H(a,8), and H(b,8). On each relevant turn the reference layout either excludes the slot or makes its placement sever B's route to row 1. The projection checks this for every possible B pawn square, including any jumps or newly enabled diagonals. Further deletions cannot restore a severed route. The verifier also checks that B cannot reach row 1 or occupy any of A's next squares before the finish.

The alternative b5 start after V(b,6) had three uncovered B replies in the tested route family. The winning wall policy uses the exact board before b5. The V(c,7) transfer and earlier histories in both opening branches remain open.

[Complete certificate summary and exact history](93-b6-complete-check.json) · [Replay of the last two replies](93-replay-b6-complete.py) · [Stage 92 replay for the other 93 replies](92-replay-b6-policies.py).
