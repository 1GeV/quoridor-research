# Stage 107 — One-wall transfer of the seam policy

Apply the Stage 100 approach and assume B has placed exactly one wall in the six replies through half-turn 54. A is at c5 with the turn and stocks (3,3). B's other five actions were ordinary steps from f4. The verifier considers 82 possible wall layouts across the seventeen projected five-step endpoints, filtered by current goal connectivity. It certifies a full-rule A win for 75 of the layouts, across every actual defender square in each covered layout. The longest certified line finishes by half-turn 79.

The two layouts with H(a,7) or H(b,8) are covered by Stage 104. The missing guard is legal for every projected defender in each corresponding layout. In the other covered layouts, A plays b5 and applies the fixed-route certificates from the policy file. Each leaf is an ordinary route with at most one late A wall. Some continuations after B plays H(a,7) start by placing V(b,8). The checker then covers every legal reply to that placement through the same finite family, with an explicit split by B square where needed. It checks compatibility and both current routes for all A placements. It also checks each future cut and pawn contact using the Stage 103 projection.

| One early B wall | Remaining obligation |
|---|---|
| V(b,4) or V(b,5) | The b5 start is unavailable. |
| H(d,5), H(d,7), V(b,6), V(d,5), or V(d,6) | After b5, the reply H(a,7) lacks a continuation in this certificate. Every other immediate B reply is covered. |

Across the layouts where the checker uses b5, it independently replays the stored policies for 6,197 first B observations. A single observation can cover all pawn moves, and its projection may include extra defender squares or stays. The reported omissions are limits of the given certificate. The unproved one-wall layouts, other seam arrivals, and the standard opening remain open.

The default command replays the saved certificate without policy search. The optional `--generate` argument regenerates the certificate using a finite family of ordinary routes and walls.

```powershell
Set-Location '../ongoing'
& 'python' -B '107-verify-seam-one-wall-transfer.py'
```

[Checker](107-verify-seam-one-wall-transfer.py) · [Policy certificate and coverage summary](107-seam-one-wall-transfer-check.json)

