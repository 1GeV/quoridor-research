# Stage 102 — The west roof pair at the seam arrival

Use the Stage 100 response to V(c,4) in the exact V(c,8) history. Suppose B places exactly H(a,7) and H(b,8) across the five approach turns and takes three pawn steps. A reaches c5 on half-turn 53 and B has the turn, with stocks (3,2). A then wins within sixteen half-turns.

If B replies H(c,5), use c5–b5–b6–b7–c7–c8–b8–a8–a9. After every other reply use c5–c6–c7–c8–b8–a8–a9. A spends no additional walls. The verifier obtains eleven possible B squares from three ordinary pawn steps in the reference layout after V(d,3). Each reply is checked on the layout with both roof walls present. The policy passes 820 immediate replies across these eleven squares, including all 74 replies in the exact c5/e4 example. The fixed-route proof tests route legality of every geometrically compatible cut and includes wall-enabled diagonal pawn moves in its projection.

Stage 103 covers the pair appearing by half-turn 54 with arbitrary additional B walls, at a later uniform deadline.

[Checker](102-verify-seam-west-roof-win.py) · [Exact example and reply audit](102-seam-west-roof-win-check.json) · [Stage 103](103-seam-guarded-continuation.md)

