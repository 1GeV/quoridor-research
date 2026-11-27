# Stage 130. Coverage at the V(c,7) d6 predecessor

At half-turn 47 in the exact V(c,7) history, A is at d6 and B is at c4 with the turn. The reserves are (4,5). A has a certified win by half-turn 65 after 86 of the 93 legal B replies.

After b4, A plays c6 and enters the exact Stage 129 position. For the other certified replies, A places H(b,5) in 83 cases and V(a,7) in two. The checker enumerates every subsequent legal B reply to those placements and verifies 7,245 route leaves. Both goal routes must exist after an A placement. The checker uses the one- and two-edge projection for defender pawn moves. It tests every compatible cut of every remaining route edge at the turn when B could play it.

The seven outstanding replies are d4, c5, H(b,8), V(a,8), V(b,5), V(b,6), and V(c,5). The policy file records the first failing response for each tested A action. After V(c,5), the ordinary edge d6–c6 is closed. This move requires a different approach or an independently verified continuation through the lower crossing.

```powershell
Set-Location '../ongoing'
& 'python' -B '130-verify-vc7-d6-partial.py'
```

[Verifier](130-verify-vc7-d6-partial.py) · [Exact history and route certificates](130-vc7-d6-partial-check.json)

