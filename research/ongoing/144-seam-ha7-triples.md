# Stage 144. Guard transfer to other H(a,7) triples

Apply the Stage 143 finish to each of the 356 remaining Stage 122 triples containing H(a,7). The checker proves 70 full-rule wins and excludes one projected arrival by static goal connectivity. This completes another 64 parent pairs. The cumulative coverage is 2,506 of 3,139 two-wall layouts and the number of open wall triples falls to 1,248.

The triples come from the same b5 arrival on half-turn 56 as Stage 143. For each layout, the certificate covers every B square in the four-pawn-move projection that satisfies current goal legality. A places V(b,8) if it is absent. If that slot is already occupied by V(b,8), A plays H(a,8). With either guard the checker verifies both players’ routes at placement and accounts for every legal B action, including either using B’s last wall or moving its pawn and retaining the wall. The winning continuations use the fixed routes or the bounded pawn check from Stage 143.

The remaining V(b,6), H(a,7), V(b,8) triple takes the H(a,8) repair and wins by half-turn 81. The other 69 wins finish by half-turn 67. The triple H(a,7), H(c,7), V(b,7) fails the current goal-route test, so it contributes no legal position.

The chosen guard fails placement legality in 70 triples. The first failed sufficient test is the B pawn reply in the other 215 unresolved H(a,7) triples. The test checks a finite menu of ordinary routes and makes no outcome determination when the menu fails. These cases require a different guard or an adaptive approach after the pawn reply.

```powershell
Set-Location '../ongoing'
& 'python' -B '144-verify-seam-ha7-triples.py'
```

[Verifier](144-verify-seam-ha7-triples.py) · [Per-triple outcome certificates and remaining parent pairs](144-seam-ha7-triples-check.json)
