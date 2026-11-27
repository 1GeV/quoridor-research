# Stage 148. Full coverage with two early seam walls

Start at the exact V(c,8) seam position after A places V(d,3) on half-turn 43. A follows d4, d3, c3, c4, c5 as in Stage 100. Suppose B places exactly two walls during half-turns 44 through 54. After half-turn 54, A forces a win by half-turn 91 against every legal continuation. The proof covers all 3,139 wall pairs in the Stage 113 projection, with the eligible defender squares for each pair and actual stocks (3,2).

The two remaining cases from Stage 147 arise after A plays b5 and B places its third wall on half-turn 56. In each case A starts at b5 with the turn and stocks (3,1).

| Three B walls | A wall | A pawn route |
| --- | --- | --- |
| H(a,8), V(b,7), V(d,5) | V(b,4) | b5–b6–c6–c7–c8–c9 |
| H(a,8), V(b,8), V(d,5) | V(b,5) | b5–b6–b7–c7–c8–c9 |

Both guards are legal for every square in the fifteen-square defender projection. The checker then verifies the route after every possible reply to the guard and every later legal action using the wall-cut and occupancy tests. Each branch wins by half-turn 67. The certificate also includes a replayed standard-opening history for each triple, with the third wall V(d,5).

The coverage combines the Stage 113 pawn transfer and its repairs with the already verified wall continuations. Stage 126 finished the c6 family, with its longest checked continuation reaching half-turn 91. Stages 120–122 and 143–148 finish the b5 family. Stages 105, 117 and 123 cover the remaining start families. The remaining seam obligations are histories in which B has already spent three or four walls by half-turn 54. Alternative B actions before the seam also remain open.

```powershell
Set-Location '../ongoing'
& 'python' -B '148-verify-seam-two-wall-complete.py'
```

[Verifier](148-verify-seam-two-wall-complete.py) · [Exact histories and coverage](148-seam-two-wall-complete-check.json) · [Projected layout classification](113-seam-two-wall-pawn-transfer.md)
