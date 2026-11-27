# Stages 196–197. Complete continuations for five cut replies and an adaptive transfer for the full V(e,3) frontier

At half-turn 43 of the Stage 192 history, A has just placed V(e,3). A is at d5, B is at g4 with the turn, and both have three walls. The full menu has 80 legal B replies.

## Full-rule wins for six immediate replies

V(d,4) has the Stage 192 finish by half-turn 91. Stages 195–196 give an A win by half-turn 75 after each of H(c,5), H(d,5), H(e,4), H(f,4), and V(d,5).

Stage 196 uses the protected routes and the projected B squares from Stages 193–194. A reaches b5 on half-turn 59 and observes B's reserves after 60. With two B walls spent since half-turn 44, the Stage 194 route tree finishes by 73. With zero spent, A plays b6 and applies the policy for the exact B square. With one spent, b5–b6 is protected by the full-wall route tests and B cannot be adjacent to b6 at the relevant time. If B makes an ordinary pawn reply, the exact child equals the result of placing the earlier wall after b6 in the corresponding zero-spend policy. If B places the last wall, the proof uses the spent-wall route tree from b6. The one-spend move and wall alternatives finish by 75 and 73 respectively.

| Immediate reply | Number of b5 policies | Verified wall–pawn transfers |
| --- | ---: | ---: |
| H(c,5) | 19 | 1,412 |
| H(d,5) | 19 | 1,359 |
| H(e,4) | 18 | 1,316 |
| H(f,4) | 18 | 1,292 |
| V(d,5) | 19 | 1,375 |

## Adaptive transfer after the H(e,4) cut

There are 76 initial B replies on half-turn 44 for which A can play e5 and B can then cut e5–e4 with H(e,4). This includes all four initial pawn replies. Against each of these 76 replies, the same adaptive policy reaches b5 against all remaining B play.

- If B's reply to e5 is H(e,4), take e5–d5–d4–e4 and then e3–d3–c3–b3–b4–b5. Arrival is by half-turn 63.
- For every other reply to e5, take e4–e3–d3–c3–b3–b4–b5. Arrival is by half-turn 59.

The verifier checks the first move and the H(e,4) branch exactly. On the second branch it excludes H(e,4) solely from the first B cut test and otherwise includes every compatible wall that deletes a remaining route edge. A wall is ruled out only when its two-edge deletion would violate a required route on the reference layout for the current A square or every projected B square. Further deletions preserve such a violation. The pawn envelope includes stays and every two-edge path through A along the reference edges, so it contains all straight and diagonal jumps even after further walls. Each branch checks the pawn envelope for occupancy of A's next destination and for earlier B goal arrival.

The four replies outside the 76-case adaptive claim are V(d,4), V(d,5), H(e,4), and H(f,4). Each has a separate full-rule win. The adaptive result thus provides a b5 transfer for every one of the 74 immediate replies whose full-rule outcome still needs a proof. The corresponding b5 finishes must cover the actual B squares, added walls, and remaining stocks. In particular, the four pawn replies retain three B walls until B places the first one.

    $quoridorPy = 'python'
    & $quoridorPy -B '196-verify-ve3-other-entrance-continuations.py'
    & $quoridorPy -B '197-verify-ve3-he4-switch.py'

[Stage 196 exact policy replay](196-ve3-other-entrance-continuations-check.json) · [Stage 197 coverage and projected arrivals](197-ve3-he4-switch-check.json)
