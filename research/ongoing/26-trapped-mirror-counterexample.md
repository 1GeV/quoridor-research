# Noncentral reflection through first contact can lose with no walls left

Under the standard 9×9 rules, restrict B to exact row reflection before A's first entry onto row 5. Let B choose arbitrary legal actions starting immediately after that entry.

**Proposition.** A can defeat this policy. There is a 31-half-turn prefix reaching (e5,e6,B) with no walls left. B has exactly two legal moves, the jump to e4 and the step to e7. A can then force victory in nine further half-turns after either move.

## Witness

Play these reflected pawn rounds on the empty board.

| A | B |
|---|---|
| d1 | d9 |
| d2 | d8 |
| d3 | d7 |
| d4 | d6 |
| e4 | e6 |

While the pawns remain on e4 and e6, A then places V(d,3), V(e,3), H(e,2), H(a,1), H(e,1), H(h,1), H(a,2), H(h,2), H(a,4), and H(h,4) in order. B reflects each slot. Neither vertical wall touches row 5. The Python checker verifies every ply of this prefix including both static goal routes after each wall. Both players have used their ten walls. A now steps from e4 to e5.

The walls make e4 and e3 a two-cell pocket entered through e5. Reflection makes e6 and e7 the corresponding upper pocket. After A occupies e5, B at e6 can step to e7 or jump straight to e4. Both lateral edges at e6 are closed and diagonal jumps are unavailable along the contact edge.

A takes the ordinary route d5, d6, d7, d8, d9 after either reply. For each stage the verifier enumerates every B pawn position consistent with the route. It checks that A can make the next prescribed move from each position and that B cannot reach row 1 after any of the first four A moves. For reply e4 the verifier checks 2, 5, 12, and 26 B reply edges at those stages. For reply e7 the counts are 1, 2, 5, and 12. A reaches row 9 on the fifth move. In particular the result does not depend on B selecting the jump.

This falsifies the use of exact reflection through first contact as a B safety policy once noncentral vertical walls are included. It also falsifies an extension of Stage 22 to symmetric layouts with an intact middle row. The premise that the layout is reachable under reflection holds because A occupies e4 before creating the pocket. B can still deviate before contact in the unrestricted root game.

[Independent checker](26-verify-trapped-pivot.py) · [Output](26-trapped-pivot-check.json)
