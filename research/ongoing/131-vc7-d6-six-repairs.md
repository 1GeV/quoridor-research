# Stage 131. Six more replies at d6 in the V(c,7) history

At half-turn 47 of the exact V(c,7) history, A is at d6 and B is at c4 with the turn and stocks (4,5). Together with Stage 130, the certificate proves that A wins by half-turn 65 after 92 of the 93 legal B replies.

| B's first reply | A's response | B reply triggering another choice | A's continuation |
|---|---|---|---|
| d4 or c5 | H(b,5) | d5 | H(d,5) |
| H(b,8) or V(a,8) | H(b,5) | V(b,6) | c6 |
| V(b,5) | c6 | c5 | H(c,5) |
| V(b,6) | H(b,5) | H(b,8) or V(a,8) | c6 |

The verifier enumerates every legal B reply to each displayed A action. After any branch without a further listed choice, the policy provides a checked ordinary route with at most one A wall. Across the six root replies, the verifier checks 1,088 route leaves. It also checks three exact state equalities, including the d4 and c5 lines after B reaches d5 and A places H(d,5).

The only outstanding reply is V(c,5), which cuts d6–c6. Its lower crossing remains a separate obligation. The standard root remains open.

```powershell
Set-Location '../ongoing'
& 'python' -B '130-verify-vc7-d6-partial.py'
& 'python' -B '131-verify-vc7-d6-six-repairs.py'
```

[Verifier](131-verify-vc7-d6-six-repairs.py) · [Policies and exact histories](131-vc7-d6-six-repairs-check.json)

