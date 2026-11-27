# Stage 133. Full-rule win after the blocked west crossing

Replay the Stage 132 blocking history through B's H(c,4) on half-turn 54. A is at d4 and B is at c4. A has the turn and the wall reserves are (3,1). A wins by half-turn 93 against every legal continuation.

A plays e4. B has seventy legal wall replies and one pawn reply, d4. The verifier checks a pawn-only win within 31 half-turns whenever B spends its final wall during the eastern approach. If B keeps that wall, A advances along e3–d3–c3, choosing a legal move to one of the next two squares in that order. The checker covers the resulting seven exact c3 positions with a live B wall. Their B squares are c4, d3, e4, e6, f3, f5 and g4.

From c3, A uses an analogous order through b3–b4–b5–b6–b7. At b7, the Stage 126 upper continuation checks direct goals, short routes with an optional A wall, and up to two further pawn moves with exact reply enumeration. After B spends its final wall, the checker may instead apply a shorter route or a bounded pawn-only policy. Each explicit A choice uses the exact straight and diagonal jump rules. The verifier takes the maximum of the bounds over every legal reply to the chosen action.

This proves a full-rule win from the specific Stage 132 blocking history. The larger frontier after V(c,5) still needs a continuation for the other replies.

```powershell
Set-Location '../ongoing'
& 'python' -B '133-verify-vc7-vc5-blocking-history-win.py'
```

[Verifier](133-verify-vc7-vc5-blocking-history-win.py) · [Exact history and bounds](133-vc7-vc5-blocking-history-win-check.json)

