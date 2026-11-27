# Stage 165. c6 covers 149 more wall pairs

In the exact V(c,8) history at d5/f4 after half-turn 41, B places a wall, A plays c5, and B places a second wall other than V(c,4). For 149 additional layouts containing V(b,4) or V(b,5), A plays c6 and forces a win by half-turn 61 against every legal continuation. The stocks at the c5 decision are (4,3). The results bring cumulative coverage to 3,059 of 3,890 layouts.

The verifier checks one reference policy for each cut of c5–b5. After c6, the policy gives a route, possibly after one placement, or one explicit preparatory action followed by a route contingent on B’s reply. The checker verifies that B cannot be adjacent to A before either of these grouped pawn replies. Therefore a hidden earlier wall cannot enable a new diagonal at either grouped reply. At route leaves the broader projection includes all two-edge paths through A.

To transfer a policy, keep the reference cut and install the other early wall. The verifier checks that it preserves c5–c6 and any prescribed ordinary preparatory move. At an A placement it checks compatibility and both goal components for the actual board. It drops conflicting B placements and verifies every remaining route on the extended board via the Stage 163 cut and occupancy argument. Both orders yield the same state after half-turn 44.

The 74 additions using the V(b,4) reference finish by half-turn 61. The 75 additions using the V(b,5) reference finish by half-turn 57. There are 831 open pairs, including 22 within the c6 transfer classes. In two of those 22, H(c,5) closes c5–c6 as well. The other 20 require a different c6 policy or a different A action at c5.

```powershell
Set-Location '../ongoing'
& 'python' -B '165-verify-d5-c6-wall-transfer.py'
```

[Verifier](165-verify-d5-c6-wall-transfer.py) · [Reference policies and remaining pairs](165-d5-c6-wall-transfer-check.json)
