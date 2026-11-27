# Stage 134. Obstructions to the next west crossing

Use the Stage 132 policy after V(c,5) in the V(c,7) history. A places V(d,5) and then moves to d5. On half-turn 53, prefer c4, then d3, then d4 among the available moves. If A reaches c4, the pawn has crossed west. In the other two cases, examine A's pawn turn after B's half-turn 54 reply.

## From d4

While A stays east, d4–c4 survives. Stage 132 shows that the only compatible wall deleting it would also delete d3–c3 and leave A without a goal route. If c4 is vacant, A can step to it. If B occupies c4, A can jump to b4 when c4–b4 is open. With that landing edge closed, any open edge from c4 to c3 or c5 gives A a diagonal.

To forbid all three landings requires one wall from each of the following disjoint sets.

| Closed edge | Wall choices |
|---|---|
| c4–b4 | V(b,3), V(b,4) |
| c4–c3 | H(b,3), H(c,3) |
| c4–c5 | H(b,4), H(c,4) |

B has had three turns since V(d,5), so these three deletions use all three turns. B stays at c4. Of the eight triples, four have a geometric conflict and three disconnect the goal routes. The only legal triple is V(b,4), H(c,3), H(c,4). The verifier replays both legal orders, each reaching the exact Stage 133 position. Thus from d4 A either crosses west immediately or has the Stage 133 win.

## From d3

If V(c,2) is absent, d3–c3 survives. The only other placement that could close it is V(c,3), which would isolate A east of both crossings. A can step to c3 when it is vacant. If B is on c3, A can jump to b3 unless that edge is closed. The only compatible wall closing c3–b3 is V(b,3). With V(b,3) present, H(b,3) cannot close c3–c4. H(c,3) is absent as well in this contact case. A reached d3 by jumping B at d4, using d4–d3, and B's next move to c3 was a pawn move. A can therefore take c4 diagonally.

The remaining immediate crossing obstruction is d3 with V(c,2) present. The exact recorded example reaches A d3 and B d4 with stocks (3,2) in that case. All crossing results concern arrival in files a–c. Winning continuations from the other western arrivals still need verification.

```powershell
Set-Location '../ongoing'
& 'python' -B '134-verify-vc7-crossing-obstructions.py'
```

[Verifier](134-verify-vc7-crossing-obstructions.py) · [Wall triples and exact histories](134-vc7-crossing-obstructions-check.json)

