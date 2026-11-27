# Stage 154. Three early walls including the joint V(b,4) and H(c,5) cut

Start at the exact Stage 100 seam and follow its approach to c5. Suppose B spends exactly three walls by half-turn 54, including V(b,4) and H(c,5). A plays c4 and forces a win by half-turn 87 against every legal continuation.

On the reference board with those two walls, c4 is the only ordinary neighbor of c5. The actual third wall cannot close that edge because A must still have a route from c5 to row 9. The three-step B projection has no square at c4 or among its reference neighbors, so the move is legal and B's next pawn move is ordinary.

If B moves its pawn, the resulting square lies in the four-step projection. The resulting state matches the Stage 117 certificate obtained by starting with V(b,4) and H(c,5), playing c4, and then observing the third wall on half-turn 56. That certificate checks all eligible B squares on each such graph, including the contact at d4.

If B spends its last wall, the board has four new walls and B is still in the three-step projection. The checker uses eight reference boards to verify a route through c3 and b3, switching the route when it observes one of its compatible legal cutters already on the board. These continuations use only ordinary pawn moves and win by half-turn 77.

The remaining three-early-wall seam problem is V(b,5) on an arrival where H(a,8) is illegal and no earlier guard or route certificate applies.

```powershell
Set-Location '../ongoing'
& 'python' -B '154-verify-seam-joint-cut-transfer.py'
```

[Verifier](154-verify-seam-joint-cut-transfer.py) · [Reference routes and bounds](154-seam-joint-cut-transfer-check.json)
