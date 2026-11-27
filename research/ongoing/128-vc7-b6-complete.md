# Stage 128. Full-rule win at b6 in the V(c,7) history

From the exact Stage 127 position after half-turn 51, A wins by half-turn 65 against all 93 legal B replies. Stage 127 covers 90 replies. This checker verifies the three remaining continuations.

| First B reply | A response | Immediate B replies covered | Bound after first B reply |
|---|---|---:|---:|
| V(b,6) | V(a,7) | 84 | 7 half-turns |
| H(a,7) | H(b,5) | 85 | 13 half-turns |
| c5 | b7 | 93 | 13 half-turns |

After c5 and b7, B's H(a,7) reply requires H(b,5). The checker enumerates every B response to that wall. It also verifies that c5 and H(a,7) commute around b7, yielding the same pawn pair, layout, reserves and turn. The earlier H(a,7) branch has its own policy that plays H(b,5) immediately.

All routes use the exact current wall layout and the usual straight-jump rule when an explicit move is required. At a fixed-route leaf, the proof permits every one- and two-edge defender path through the other pawn and rules out every future legal cut of a required edge. Both route requirements are checked when A places a wall. The end of the exact prefix and the scoped three-branch policy are stored for replay.

The preceding B turn is after A c6 on half-turn 49. A continuation from that position must cover all replies before A can reuse this b6 certificate. The V(c,7) opening branch and the standard root remain open.

```powershell
Set-Location '../ongoing'
& 'python' -B '127-verify-vc7-b6-transfer.py'
& 'python' -B '128-verify-vc7-b6-complete.py'
```

[Checker](128-verify-vc7-b6-complete.py) · [Policies and exact histories](128-vc7-b6-complete-check.json)

