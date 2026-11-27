# Stage 94 — Full-rule win before B's reply to b5

In the V(c,8) history, A has just played b5 on half-turn 45. B is at d4 with the turn. The reserves are (4,5). A forces a win by half-turn 61, within 16 half-turns from the position. The checker replays the full history from the standard opening and accounts for all 95 legal B replies.

A plays V(a,7) followed by b6–b7–b8–b9 after 89 replies. The route includes four pawn moves. The projection verifies that no legal B wall can close the remaining route and that no B pawn reply can occupy the next destination or reach row 1 first. Six walls require a different plan.

| B reply on half-turn 46 | A continuation | Half-turns after the reply |
|---|---|---:|
| H(a,7) | V(b,8), then a checked route selected after observing B's reply | 13 |
| H(a,8) | H(b,7), then b6–b7–a7–a8–b8–c8–c9 | 15 |
| H(b,7) | H(a,8), then b6–b7–a7–a8–b8–c8–c9 | 15 |
| H(b,8) | H(b,7), then b6–b7–a7–a8–a9 | 11 |
| V(a,7) | b6–b7–b8–b9 | 7 |
| V(a,8) | H(b,7), then b6–b7–a7–a8–a9 | 11 |

After V(b,8) in the H(a,7) branch, four B replies permit a nine-half-turn continuation and 84 permit an eleven-half-turn continuation, measured from the next A turn. The checker enumerates the full set of B replies and validates each selected A wall and the remaining route. A separate diagnostic found a continuation after 86 of 87 replies to V(b,7), with V(b,5) outside the tested policy. The proof uses V(b,8).

These results settle the exact reachable b5 position. The c5 predecessor, earlier deviations, and the empty-board outcome remain open.

[Exact history and full replay](94-b5-complete-replay.json) · [Replay of 94 direct continuations](94-replay-b5-direct-finishes.py) · [Replay after H(a,7)](94-replay-b5-complete.py).
