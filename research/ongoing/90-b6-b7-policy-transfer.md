# Stage 90 — Moving the b7 policy back to b6

A is at b6, B is at c4 with the turn, and the wall stocks are (4,5). The two exact histories are the Stage 89 histories with their last two actions removed. They end on half-turns 51 and 47, respectively. A can answer 90 of the 95 legal B replies in the V(c,8) history by playing b7 and following a checked continuation. The longest bound is thirteen half-turns after B's reply. The initial transfer on the V(c,7) history verifies six of 93 legal B replies, with a bound of seventeen half-turns.

The transfer checker regenerates every legal B reply after b7 on the actual board. For a reply with the six open edges and the pawn separation in Stage 86, the b8 policy applies. Otherwise it checks an earlier repair wall or a direct ordinary route. If necessary it tests c7, regenerates every legal B response, and checks the corresponding route by Stage 89's wall and pawn projection. This uses actual B stocks when enumerating each exact decision. The proofs for the subsequent fixed routes retain the monotone route-legality argument of Stage 88.

The first V(c,8) transfer covered 85 replies. Three more follow by reusing a repair indexed by B's earlier wall. Two more use H(b,4) after reaching b7 and observing the next B reply. After H(b,7) followed by H(a,8), the route is b7–a7–a8–b8–c8–c9. After V(b,7) followed by H(a,7), the route is b7–b6–c6–c7–c8–c9. Both exact branches keep B at c4 before the repair. The other B replies in those two subtrees have their own plans in the replay.

Five initial V(c,8) replies still require coverage. The earlier c5 pawn reply and the walls H(a,7), H(a,8), H(d,7), and V(b,6) leave a first failing branch in the tested policy. A follow-up allowing a second adaptive decision at c8 closes two of these inner branches and exposes new ones. No outcome follows from a missing plan.

[First transfer checker](90-check-b6-b7-policy-transfer.py) · [Extra-route checker](90-retry-b6-extra-routes.py) · [Exact histories and verified policies](90-b6-b7-policy-transfer-extra-check.json) · [Follow-up c8 audit](91-b6-b7-policy-transfer-c8-check.json).
