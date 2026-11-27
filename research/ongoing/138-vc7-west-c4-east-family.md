# Stage 138. Four c4 arrivals with B still east

Use the exact V(c,7) history through V(c,5) and A's V(d,5) repair. Suppose B uses pawn moves until A first crosses west under the approach in Stages 132 and 134. Four of the resulting positions have A at c4, B to move at e3, e4, e5 or f4, and stocks (3,4). A wins each of these positions by half-turn 75 against every legal continuation.

The verifier enumerates the pawn-only approach to reconstruct eleven exact arrival positions and checks a standard-opening history for each of the four selected positions. It uses a common policy for the four positions through the next two B replies. After a B wall, the board is exact and the possible B squares are filtered by goal connectivity. For a pawn reply, the verifier lists the actual legal pawn destinations on the current board.

The default A action after B's reply to the crossing is V(a,7). If B has already placed that wall, A can start the finish immediately. Against H(a,7), H(a,8), H(b,8) or V(a,8), A chooses c5. Against H(b,7) or H(c,4), A chooses b4. After the next B reply, the certificate prescribes an ordinary route, sometimes with one A placement. It accounts for all 80 first observations and 5,620 second observations. A route can depend on the exact B square if the shared route test fails.

With Stage 137, five of the eleven pawn-only approach arrivals have full-rule win certificates. The other six arrivals include pawn contact west of the seam. The full V(c,5) branch also requires coverage of B wall placements before the crossing.

```powershell
Set-Location '../ongoing'
& 'python' -B '138-verify-vc7-west-c4-east-family.py'
```

[Verifier](138-verify-vc7-west-c4-east-family.py) · [Exact histories and policies](138-vc7-west-c4-east-family-check.json)

