# Stage 161. Every delayed V(c,4) cut at d5

Use the exact d5/f4 position on half-turn 41. Suppose B places any legal first wall other than V(c,4), A plays c5, and B then places V(c,4) on half-turn 44. A wins by half-turn 91 after each of the 85 legal histories of this form.

In 80 histories A can place V(d,3) on half-turn 45. On that board the two goal paths are preserved, and the layout is the Stage 100 reference plus the first B wall. The next reply selects a verified seam certificate.

- If B moves its pawn, the destination is one ordinary step from f4 on the Stage 100 reference. The one-step layer is contained in the five-step layer by backtracking. The stocks are (3,3), so Stage 112 applies.
- If B places a wall, B stays at f4, which is in the four-step layer. The stocks are (3,2), so Stage 148 applies.

The checker verifies the exact projection and stocks for all 312 pawn replies and 6,112 wall replies in these 80 histories.

If B placed V(d,3) first, the position on half-turn 44 has the Stage 100 reference layout at c5/f4 with stocks (4,3). The six-step projection contains f4. Stage 106 uses stocks (3,4) on this layout and pawn pair. Giving A an extra wall and removing a B wall preserves its win because copied legal actions have the same board effects and B has a subset of its former choices.

The four first walls H(c,3), H(d,3), H(d,4), and V(d,4) make V(d,3) illegal. In each of these histories A plays b5 on half-turn 45. The verifier checks all legal replies and verifies their continuations through the Stage 158 route and repair tests. These four branches win by half-turn 61.

```powershell
Set-Location '../ongoing'
& 'python' -B '161-verify-d5-delayed-seam.py'
```

[Verifier](161-verify-d5-delayed-seam.py) · [Exact policies and deadlines](161-d5-delayed-seam-check.json)
