# Stage 153. Three early walls with V(b,5) and legal H(a,8)

Start at the exact Stage 100 seam and follow its approach to c5. Suppose B spends exactly three walls by half-turn 54, one of them V(b,5). If A can legally place H(a,8) at the observed arrival, A places it and forces a win by half-turn 77 against every legal continuation.

If B moves its pawn, that action is ordinary. Its destination belongs to the four-step B projection. One of the two other early walls can be paired with V(b,5) in the Stage 113 class assigned H(a,8). The only walls excluded from that pair class, among pairs appearing in the audit, are H(a,7), H(a,8), H(b,8), V(a,7), and V(a,8). H(a,8) is unoccupied and legal in the actual position, which excludes an earlier H(a,8), H(b,8), or V(a,8). H(a,7) and V(a,7) conflict with each other. At least one of the two walls can therefore be selected for the pair. The pair satisfies both goal tests after deleting the remaining early wall. That deletion preserves the needed routes for the actual B square after its reply, which lies in the reference projection.

The actual position after B's pawn move equals the position checked in Stage 123 after A places H(a,8) on the selected pair and B adds the remaining early wall. Both stocks and both pawn squares agree. The Stage 123 wall-reply certificates apply by half-turn 77.

If B spends its last wall, the board contains five walls beyond the Stage 100 prefix, including V(b,5) and H(a,8). The verifier applies the Stage 149 route argument to this graph. It starts with those two walls tracked and checks all compatible legal early cutters at each of six reference nodes. The defender lies in the three-step projection. A has a pawn-only win by half-turn 75 in this branch.

```powershell
Set-Location '../ongoing'
& 'python' -B '153-verify-seam-vb5-ha8-transfer.py'
```

[Verifier](153-verify-seam-vb5-ha8-transfer.py) · [Reference routes and bounds](153-seam-vb5-ha8-transfer-check.json)
