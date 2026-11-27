# Stage 142. All three pawn replies at the c4/c3 west arrival

After half-turn 55 of the recorded V(c,7) history, A is at c4 and B has the turn at c3, with reserves (3,4). A wins by half-turn 73 after each of B’s three legal pawn replies and five wall replies, against every subsequent legal action.

| B’s reply | A’s response | A wins by |
| --- | --- | ---: |
| b3 | V(a,7) | 69 |
| d3 | V(a,7) | 69 |
| c5 | c6 | 73 |
| H(a,7) | c5 | 69 |
| H(a,8) | c5 | 73 |
| H(b,8) | c5 | 71 |
| H(c,4) | b4 | 73 |
| V(b,7) | V(a,7) | 69 |

After H(c,4), A chooses b4. If B plays b3, A puts H(b,3) behind A’s pawn. If B plays c4, A puts V(b,4) between the pawns. After H(b,8) and c5, B’s c4 reply is handled by H(a,7). The other policy branches use exact pawn exchanges and the checked route leaves from Stage 140.

The replay enumerates all 84 legal first B actions. For the seven new covered actions it checks 1,734 A-side nodes and 1,727 exact B replies. For c5 it checks that the jump to c6 reaches the Stage 141 position and replays all 85 branches of that certificate. The remaining 76 actions are wall placements.

```powershell
Set-Location '../ongoing'
& 'python' -B '142-verify-vc7-c4-c3-continuations.py'
```

[Verifier](142-verify-vc7-c4-c3-continuations.py) · [Exact history and policies](142-vc7-c4-c3-continuations-check.json)
