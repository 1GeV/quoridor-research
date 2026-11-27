# Stage 114. Four exceptions to two-wall scheduling

Use the hypotheses and immediate B pawn-reply condition of Stage 113. Three of its four exceptional layouts admit the following policies.

| B's early walls | A's move on half-turn 55 | Route after any B pawn reply |
|---|---|---|
| H(a,8) and V(b,5) | V(b,7) | c5–c6–c7–c8–c9 |
| V(a,7) and V(b,5) | c4 | c4–b4–b5–b6–b7–b8–b9 |
| V(a,8) and V(b,5) | H(a,7) | c5–c6–c7–c8–c9 |

The verifier checks the initial A move on the actual wall pair. B cannot jump on the immediate reply. Every projected B endpoint after that pawn reply then satisfies the full-rule route test from Stage 103. The selected routes admit every subsequent legal B wall and pawn move.

For H(c,5) and V(b,4), play c4. After B's pawn reply, a route with at most one optional A wall is certified at 16 of the 17 projected defender squares. The sole uncovered square is d3. The replay gives a legal standard-opening history ending on half-turn 56 at A c4, B d3, A to move with reserves (3,2). This position still needs a continuation.

Together with Stage 113, the two-wall frontier has 3,138 projected layouts fully covered for the immediate B pawn reply. The H(c,5) and V(b,4) layout has the single pawn-contact exception described above. The initial B wall replies in the conditional branches remain a separate obligation.

```powershell
Set-Location '../ongoing'
& 'python' -B '113-verify-seam-two-wall-pawn-transfer.py'
& 'python' -B '114-verify-seam-two-wall-pawn-repairs.py'
```

[Checker](114-verify-seam-two-wall-pawn-repairs.py) · [Replay and exact c4/d3 history](114-seam-two-wall-pawn-repairs-check.json)

