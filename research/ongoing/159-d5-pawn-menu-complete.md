# Stage 159. All four pawn replies at d5 are A wins

At the exact d5/f4 position after half-turn 41 in the V(c,8) history, suppose B moves its pawn. A plays c5 and wins by half-turn 61 against every legal continuation. Stage 98 covers B e4. Stages 157–159 cover B f3, f5 and g4.

The only observations left after Stage 158 were V(b,4) and V(b,5) on half-turn 44. Against both A plays c6. The certificate accounts for all 177 grouped reply observations across the two cuts. After each observation A either begins a checked route or takes one preparatory action. The verifier checks all 12,941 reply observations after those preparations, including exact pawn destinations and every legal wall. The route leaves account for later walls and defender jumps. The deadlines for V(b,4) and V(b,5) are 61 and 57 respectively.

The four pawn replies and the V(c,4) wall reply are now covered at d5. The other 90 first wall replies form the remaining frontier at that position.

```powershell
Set-Location '../ongoing'
& 'python' -B '159-verify-d5-pawn-menu-complete.py'
```

[Verifier](159-verify-d5-pawn-menu-complete.py) · [Exact histories and policies](159-d5-pawn-menu-complete-check.json)
