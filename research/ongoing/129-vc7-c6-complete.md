# Stage 129. Full-rule win at c6 in the V(c,7) history

At half-turn 49 of the exact V(c,7) history, A has just reached c6. B is at b4 with the turn and the stocks are (4,5). A forces a win by half-turn 65.

| A action after B's first reply | Number of first replies |
|---|---:|
| V(a,7) | 84 |
| c7 | 5 |
| b6 | 2 |
| H(b,5) | 1 |

The checker replays the prefix from the standard opening, then enumerates all 92 first B replies. After the chosen A action, it checks every legal B response. There are 7,632 resulting route certificates. Each prescribes ordinary pawn moves with an optional A wall. Both route requirements are tested for each A placement. The verifier checks that every remaining route edge is open and that no legal B wall can close it while it is needed. Its pawn projection includes every one-edge move and two-edge path through A, so a subsequent wall can enable a diagonal without invalidating the proof.

The exact state reached by B c4 and A b6 also matches Stage 128. The next predecessor is d6 after half-turn 47 with B at b4. A win from that state needs a policy for every B reply before the c6 arrival. The fixed empty-board opening remains open.

```powershell
Set-Location '../ongoing'
& 'python' -B '129-verify-vc7-c6-complete.py'
```

[Checker](129-verify-vc7-c6-complete.py) · [Policy and exact history](129-vc7-c6-complete-check.json)

