# Stage 166. Six further b5 reference policies

At c5/f4 after half-turn 44 with reserves (4,3), the two-wall continuation is now covered on 3,482 of its 3,890 distinct layouts. This stage adds 423 wins by half-turn 61. It retains H(b,3), H(b,4), H(c,5), H(c,7), V(b,3), or V(d,5) in the reference and applies the Stage 164 transfer test to the other installed wall.

The checker validates all reference replies and route leaves, then tests each new pair for the required pawn edge, placement legality, and preservation of the routes. After passing those tests, the reference certificate accounts for all legal B continuations on the actual graph. Every new layout has the same certified state after either legal order of the two placements.

There are 408 open layouts, with many containing H(a,7), H(b,8), V(b,6), or H(d,5). The verifier includes the exact residual set.

```powershell
Set-Location '../ongoing'
& 'python' -B '166-verify-d5-more-reference-walls.py'
```

[Verifier](166-verify-d5-more-reference-walls.py) · [Policies and residual pairs](166-d5-more-reference-walls-check.json)
