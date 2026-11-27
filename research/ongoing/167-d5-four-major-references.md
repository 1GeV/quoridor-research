# Stage 167. Four more wall families at d5

At c5/f4 after half-turn 44 with reserves (4,3), 3,796 of the 3,890 distinct two-wall layouts now have full-rule A win certificates. This stage adds 314 wins by half-turn 61, leaving 94 layouts.

| Wall retained in the reference | A action at c5 | Newly covered layouts |
| --- | --- | ---: |
| H(a,7) | c6 | 83 |
| H(b,8) | c6 | 79 |
| H(b,8) | H(a,7) | 1 |
| H(d,5) | V(b,8) | 75 |
| V(b,6) | H(a,8) | 76 |

The verifier checks all B observations and each route on the corresponding reference board. It then installs the other early wall and verifies that A's action remains legal. B is separated from A on the reference board at the next exact pawn reply, so extra edge deletions cannot introduce a new jump there. The verifier uses the Stage 165 leaf transfer to check each later ordinary route and optional wall. All later wall cuts and pawn collisions are accounted for.

The two orders of the early walls yield the same position at half-turn 44. The policy file records the verified continuation for each additional layout and lists the 94 remaining pairs.

```powershell
Set-Location '../ongoing'
& 'python' -B '167-verify-d5-four-major-references.py'
```

[Verifier](167-verify-d5-four-major-references.py) · [Policies and residual layouts](167-d5-four-major-references-check.json)
