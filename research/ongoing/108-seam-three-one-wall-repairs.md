# Stage 108 — Three repairs after H(a,7) at the seam

Use the Stage 100 approach. Suppose B placed exactly one wall through half-turn 54, and that wall was H(d,7), V(d,6), or V(d,5). A wins from c5 against all legal continuation. A starts b5 in each case. Stage 107 checks the replies other than H(a,7). Against H(a,7), use the repairs below.

| Early B wall | A wall after H(a,7) | B observations checked after the repair | Half-turn bound from the arrival after 54 |
|---|---|---:|---:|
| H(d,7) | H(c,5) | 73 | 17 |
| V(d,6) | H(c,5) | 72 | 17 |
| V(d,5) | V(b,8) | 73 | 23 |

The verifier constructs each of the three exact layouts and the set of defender squares after five ordinary pawn steps. It checks the selected A wall for compatibility and both route conditions for every projected square. A policy entry covers all legal wall replies or one grouped pawn observation. The latter includes all ordinary moves, all two-edge routes through A, and a stay. Each replayed leaf is an ordinary route, possibly preceded by one more A wall. The check rules out cuts of the remaining route by both goal components and verifies pawn progress against the defender's projected reach.

In the V(d,5) case, after A V(b,8) and B V(b,4), the defender squares d7, e6, e8, and f7 have a common repair. A places V(b,6), then plays b5–b4–b3–c3–c4–c5–c6–c7–c8–c9. The additional wall removes b6–c6 and b7–c7. The checker establishes both routes after placement and the legality of the detour against every subsequent reply. Outside those four defender squares the stored routes select by the observed B square. Three example histories replay from the standard opening through the first repair.

Stages 107–108 cover 78 of the 82 one-wall seam layouts. The remaining early walls are H(d,5), V(b,4), V(b,5), and V(b,6). After H(d,5) or V(b,6), b5 is covered except for H(a,7). The other two early walls forbid b5. The standard root and the full seam frontier remain open.

```powershell
Set-Location '../ongoing'
& 'python' -B '107-verify-seam-one-wall-transfer.py'
& 'python' -B '108-verify-seam-three-one-wall-repairs.py'
```

[Checker](108-verify-seam-three-one-wall-repairs.py) · [Replay data and exact histories](108-seam-three-one-wall-repairs-check.json)

