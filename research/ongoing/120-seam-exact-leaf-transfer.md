# Stage 120. Exact checks for an optional A wall

Use the Stage 100 approach with two B walls through half-turn 54. The checker verifies a full-rule A win by half-turn 79 in 2,058 of the 2,834 projected layouts where Stage 113 prescribes b5. Together with Stages 105 and 117, this brings full-rule coverage to 2,215 of 3,139 projected two-wall layouts.

The policy is the Stage 118 reference policy. Every pawn route still has to survive both early walls. The test changes three other conditions.

1. If a hidden wall cuts a recorded detour but the planned A placement is compatible, compute the two goal components directly on the actual graph after adding the placement. Test the routes for A and every projected B square that has its required route on the actual graph before the placement.
2. If the current graph lacks a legal route for A or for every projected B square, the observed branch is impossible. Its leaf does not need a continuation.
3. If the prescribed A wall is already on the board, A omits its placement. For a leaf, the reference proof after the wall includes the stay at each current B square, so the ordinary route can start immediately. For V(b,8) after H(a,7), use the reference pawn observation, which includes the same stay.

In each case the actual wall geometry is a subgraph of the reference used for the leaf. A checks that the initial route edges are open. Subsequent B pawn moves lie in the existing one- and two-edge projection, even when wall deletions enable a diagonal. An actual B wall deleting a required edge would also have legal goal routes in the reference with that wall. The reference checker excludes that possibility.

The audit made 4,911 exact tests of A placements. Its bitset component operation grows the set of visited squares by every open horizontal and vertical edge until the set stops growing. The verifier compares those operations with the ordinary goal-component checker on all reference leaf layouts, before and after their optional walls. Stage 119 replays the reference leaves. The saved audit gives the accepted pairs and the first sufficient test that failed on each remaining pair.

The uncovered layouts include 776 of the b5 family and 148 layouts assigned c6 or H(a,8). The earlier V(c,7)/V(c,8) branches and the opening remain open.

```powershell
Set-Location '../ongoing'
& 'python' -B '119-verify-seam-pocket-transfer.py'
& 'python' -B '120-verify-seam-exact-leaf-transfer.py'
```

[Checker](120-verify-seam-exact-leaf-transfer.py) · [Audit and remaining pairs](120-seam-exact-leaf-transfer-check.json)

