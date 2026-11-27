# Stage 100 — Forced arrival at c5 after V(c,4)

Start from the Stage 99 d5 position after B plays V(c,4) on half-turn 42. A can place V(d,3), then play d4, d3, c3, c4, c5 on its next five turns. This guarantees arrival at c5 on half-turn 53 against every legal B continuation. At arrival, B still occupies columns d–i in rows 3–8 and has the turn. The full set of 32 projected B squares and the exact history are in the replay. A has three walls left, and B has between zero and four. Future play from c5 remains open because B may have added walls affecting the finish.

## Proof

V(d,3) is legal on half-turn 43. It deletes d3–e3 and d4–e4, leaving every edge of d5–d4–d3–c3–c4–c5 open. The reference layout makes d5–d4–d3 the only ordinary approach from the east to d3–c3.

At each following B turn, the verifier computes the possible defender squares from its earlier squares. It includes a stay for a wall turn. It projects ordinary moves, straight jumps, and diagonal jumps, allowing any compatible added wall to close the straight-landing edge unless that edge is in the protected remainder of the route. An actual pawn move is included because walls only remove edges. A newly enabled diagonal can only result from deletion of its straight-landing edge.

For each B turn and each wall compatible with the reference layout that could cut a remaining route edge, the verifier tests the two unoccupied-board goal components after adding that wall. The wall either disconnects A at the current square from row 9 or disconnects every projected B square from row 1. Further deletions preserve those disconnections. Thus the wall is illegal in every represented actual position. All remaining edges stay open. The verifier rules out occupation of A's next square and a B arrival at row 1 at each step. Induction over the five B turns proves the route and the bound.

For example, placing H(d,4) to cut d5–d4 or H(c,3) to cut d4–d3 would strand A on the eastern side while that edge is still needed. Once A reaches c3, H(c,3) would sever c3–c4 but also disconnect every projected B square from row 1. The route rule protects that edge through the location of the other pawn.

[Exact history and replay](100-d5-seam-transfer-check.json) · [Verifier](100-verify-d5-seam-transfer.py).
