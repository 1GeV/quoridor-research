# Stage 162. Full-rule win after V(a,7) at d5

In the exact V(c,8) opening history, suppose B places V(a,7) on half-turn 42. A starts at d5 against B at f4 with reserves (4,4). A plays c5 and forces a win by half-turn 91 across all 89 legal B replies.

| B reply on half-turn 44 | Replies in class | Deadline |
| --- | ---: | ---: |
| Pawn move | 4 | 61 |
| V(c,4) | 1 | 91 |
| V(b,4) or V(b,5) | 2 | 55 |
| Other wall | 82 | 53 |

The pawn replies use the exact Stage 160 transpositions. The V(c,4) reply uses Stage 161. If B plays V(b,4) or V(b,5), A plays c6. The checker verifies all 171 replies to c6 across those two layouts. The other 82 walls permit an ordinary route using the two goal-component tests and the projection of B's possible pawn moves. Those routes require no further A placement. The replay uses the actual wall reserves and both goal rows.

The V(c,8) position at d5/f4 after half-turn 41 now has certified A wins after six of 95 legal B replies. There are 89 first wall replies still to close.

```powershell
Set-Location '../ongoing'
& 'python' -B '162-verify-d5-va7-first-win.py'
```

[Verifier](162-verify-d5-va7-first-win.py) · [Exact history, policies and deadlines](162-d5-va7-first-win-check.json)
