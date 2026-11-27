# Stage 127. Transfer to the V(c,7) b6 predecessor

Replay the V(c,7) history through A b6 on half-turn 51. A is at b6 and B is at c4 with the turn. The reserves are (4,5). After 90 of the 93 legal B replies, A plays b7 and wins by half-turn 65.

The checker enumerates every reply after b7. Most branches use an ordinary route, optionally with an A wall. When that test fails, the policy can try c7 and verify a new route after every legal B reply to c7. Both required goal components and a conservative projection of all B pawn moves verify each route. The projection allows all two-edge paths through A and therefore includes any diagonal enabled by a later B wall.

The remaining first replies are c5, H(a,7) and V(b,6). The stored policy certificate replays without search. The optional generation pass uses a finite family of routes and wall placements.

[Checker](127-verify-vc7-b6-transfer.py) · [Policies and exact history](127-vc7-b6-transfer-check.json)

