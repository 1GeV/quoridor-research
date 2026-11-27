# Stage 98 — Full-rule win from c5

After half-turn 43 of the exact V(c,8) history, A is at c5, B is at e4 with the turn, and the stocks are (4,5). A wins by half-turn 61. The combined certificate accounts for all 95 legal B replies. Stages 95–96 supply 93 continuations. The two remaining moves V(b,4) and V(b,5) close c5–b5. A answers either with c6.

| B's reply to c5 | B replies after A c6 | Maximal continuation length from A's c6 move |
|---|---:|---:|
| V(b,4) | 91 | 17 half-turns |
| V(b,5) | 92 | 17 half-turns |

The verifier checks every B reply from the exact layout after c6. It uses an ordinary route with an optional A wall or selects a guard wall and then tests a route after every B reply to the guard. The projection admits ordinary and straight jumps and overestimates possible new diagonals through the closed straight-landing test. It conservatively includes all walls compatible with the reference layout when testing the remaining route. At the final branch of V(b,4), the following moves suffice.

- After H(b,7) or H(c,7), A plays b6. Replay checks every following B reply against an ordinary route with an optional A wall.
- After V(b,6), A places H(a,7). Of the 84 subsequent B replies, 83 admit one of the checked direct or repaired routes. H(b,8) instead requires c7–c8–b8–a8–a9. The two roof walls H(a,7) and H(b,8) confine access to the sole finish on a9. The verifier checks the remaining path against all legal route cuts and pawn interaction.

The longest checked continuation takes seventeen half-turns after B's reply to c5. The earlier B choice after A d5 still needs universal coverage. The empty-board result remains open.

[Exact history and policy](98-c5-complete-check.json) · [Composition and final branch replay](98-replay-c5-complete.py) · [Guard policy generator](97-check-c6-guards.py).
