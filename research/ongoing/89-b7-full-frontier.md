# Stage 89 — Full-rule wins from the two b7 positions

A forces a win from each exact b7 position in Stage 86. A is at b7, B is at b4 with the turn, and the wall stocks are (4,5). The V(c,7) history gives a win within 16 half-turns from B's turn. The V(c,8) history gives a win within ten. All 92 and 94 immediate legal B replies, respectively, have verified continuations. The exact opening histories are in the full-frontier replay.

The remaining three replies fill the gap in Stages 86–88.

| Earlier branch wall | B reply to b7 | Legal B replies after A chooses c7 | A win bound from after the reply to b7 |
|---|---|---:|---:|
| V(c,7) | H(a,7) | 89 | 9 |
| V(c,8) | H(a,7) | 90 | 9 |
| V(c,7) | H(a,8) | 88 | 15 |

In the two H(a,7) positions, A plays c7. On 84 and 85 of the replies, respectively, A places H(a,8) and takes c8–c9. Four replies in each case allow c8–c9 immediately. The last reply is H(b,8). A then takes c8–b8–a8–a9. The checker shows that every later wall cutting the remaining route would conflict with the board or leave a pawn without a route to its goal.

In the H(a,8) position, A also starts c7. All B replies except H(b,7) allow the protected c8–c9 finish. After H(b,7), A places H(b,5) and follows c7–b7–a7–a8–b8–c8–c9. The checker verifies every relevant wall slot at each projected pawn pair. A can use a finite policy with at most one further wall after choosing c7.

## Verification and remaining quantifier

The checker replays the exact opening histories and enumerates all legal B replies after c7. It verifies every resulting plan by the monotone route test of Stage 88, including the longer six-step continuation after H(b,5). At each B turn it accounts for every defender square reached by ordinary moves and stays. The separation tests exclude jumps along all these projections. The independent composition checker matches all immediate legal B replies at both b7 positions to the preceding stage certificates and checks the new route plans. Both deadlines are upper bounds. Earlier history branches that change the board, pawn locations, or remaining stocks before A reaches b7 still require coverage. The standard opening remains open.

[Exact histories and all 186 deadlines](89-b7-full-frontier-check.json) · [Full-frontier checker](89-verify-b7-full-frontier.py) · [Plans after c7](89-after-c7-projected-finishes.json) · [Route checker and generator](89-check-after-c7-projected-finishes.py).
