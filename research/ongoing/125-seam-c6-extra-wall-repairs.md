# Stage 125. Seventeen more third-wall groups after c6

Use the Stage 113 c6 start with exactly two B walls spent through half-turn 54. Stage 124 left nineteen projected layouts after the immediate third B wall. Fifteen more admit a checked ordinary route, with an optional A wall. For the remaining covered groups, the three walls are V(b,4), V(b,6), and either H(d,5) or V(d,5). A places H(a,7) and wins after every legal B reply. The checker covers 69 and 70 projected observations respectively. The entire wall branch still finishes within seventeen half-turns from c5.

The checker restores the exact wall triple and tests the policy across every four-step defender endpoint with a legal route. It verifies each A wall on that graph. A fixed pawn route must avoid every possible pawn interference and survive every legal compatible cut while its edges are needed. The same checks apply to the saved plans after H(a,7).

This closes 72 of the 75 projected layouts that use c6 in Stage 113. The two unresolved triples both contain V(b,4) and V(b,6). Their third wall is H(b,7) or H(c,7). In both triples, the position is A c6 with A to move and stocks (3,1). The three parent layouts that still need these continuations contain V(b,4) with H(b,7), H(c,7), or V(b,6). Across all families, 2,372 of the 3,139 projected two-wall layouts now have full-rule A wins.

```powershell
Set-Location '../ongoing'
& 'python' -B '125-verify-seam-c6-extra-wall-repairs.py'
```

[Checker](125-verify-seam-c6-extra-wall-repairs.py) · [Certificate](125-seam-c6-extra-wall-repairs-check.json)

