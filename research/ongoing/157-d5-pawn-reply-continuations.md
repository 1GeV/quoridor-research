# Stage 157. Continuations after the three other d5 pawn replies

In the exact Stage 99 position after A plays d5 on half-turn 41, consider B's pawn replies f3, f5 and g4. A plays c5. Of the 92 grouped observations for B's next turn, six now have full-rule A win certificates from all eligible squares. Every covered line wins by half-turn 61.

| First observation after c5 | A action | Deadline |
| --- | --- | ---: |
| Any pawn reply | b5 | 61 |
| H(a,7) | c6 | 55 |
| H(b,7) | b5 | 61 |
| H(b,8) | b5 | 61 |
| H(d,5) | V(b,8) | 57 |
| V(b,6) | H(a,8) | 61 |

The checker replays each exact history and verifies the grouped policy on the common board. When B places a wall, the remaining possible squares are filtered by the two goal components. When B moves its pawn, the checker takes the union of the exact legal destinations and uses the observed square if a shared route fails. In the first row B's H(a,7) after b5 requires the V(b,8) repair. Each later leaf allows any legal B reply using the cut and occupancy tests. The replay checks 525 second observations and 85 additional observations after the repair.

B's e4 reply at d5 already has the Stage 98 win. The other three pawn replies still have uncovered first-wall observations after A chooses c5. The Stage 156 V(c,4) win is independent of these continuations.

```powershell
Set-Location '../ongoing'
& 'python' -B '157-verify-d5-pawn-reply-continuations.py'
```

[Verifier](157-verify-d5-pawn-reply-continuations.py) · [Exact histories, policies and deadlines](157-d5-pawn-reply-continuations-check.json)
