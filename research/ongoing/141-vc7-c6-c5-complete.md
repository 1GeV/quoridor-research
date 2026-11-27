# Stage 141. A full-rule win from the c6/c5 contact

After half-turn 57 of the recorded V(c,7) history, A is at c6, B is at c5 and has the turn, and the reserves are (3,4). A forces a win by half-turn 73 against every legal continuation. This resolves the position immediately after A jumps over B from c4 to c6 under standard rules.

Stage 140 covers 81 of 85 B actions. For the four remaining first actions, use the following replies. The deadline is measured from the standard opening.

| B’s action | A’s response | Replies checked to A’s response | A wins by |
| --- | --- | ---: | ---: |
| H(b,7) | b6 | 81 | 73 |
| H(b,8) | H(a,7) | 77 | 69 |
| V(b,6) | V(a,7) | 76 | 65 |
| V(b,7) | V(a,7) | 76 | 65 |

The certificate uses short ordinary routes after most replies. If B plays b5 or c6 after b6, A continues to b7 and adapts to B’s replies. If B plays c7 after one of the three A placements, A jumps to c8. The verifier checks all exact replies to these actions and uses the same fixed-route criterion as Stages 139–140 at the leaves. It replays the union of the two policy files and checks that their disjoint first-reply sets cover the exact menu. Across the combined file it checks 19,501 A-side nodes and 19,416 exact B replies, plus the separate Stage 139 exchanges.

This result lifts through B’s c5 reply from the c4/c3 west arrival. The other B replies at c4/c3 still need coverage. The same proof applies to any history with the same layout, stocks, pawns and turn.

```powershell
Set-Location '../ongoing'
& 'python' -B '141-verify-vc7-c6-c5-complete.py'
```

[Verifier](141-verify-vc7-c6-c5-complete.py) · [Exact history, policies and deadlines](141-vc7-c6-c5-complete-check.json)
