# Stage 110 — V(b,5) and the west detour

Use the Stage 100 approach. Suppose V(b,5) was B's only wall in the six turns through half-turn 54. It closes c5–b5. A instead places H(a,8) on half-turn 55 and wins by half-turn 77 against all future legal B play.

The checker covers 76 observations of B's reply to H(a,8), including a single group containing all pawn replies. The default continuation is V(b,7), then c5–c6–c7–c8–c9. After H(a,7), V(b,7) or V(b,8), the same route needs no A wall. After H(d,5) or V(b,3), use V(b,8) and that route. After H(b,7), go via c6–c7–b7–a7–a8–b8–c8–c9. After H(c,7), go via c6–c7–b7–b8–c8–c9.

## The H(c,5) reply

A places H(b,7). The standard continuation is c5–c4–b4–b5–b6–b7–a7–a8–b8–c8–c9. The checker enumerates 1,148 exact legal replies to H(b,7) across all projected starting defender squares. Only B at d3 replying c3 requires adaptation. The following table gives the branch taken when B's next pawn reply cuts across the planned route.

| A action | B reply requiring adaptation | Route if B makes any other reply |
|---|---|---|
| c4 | b3 | c4–b4–b5–b6–b7–a7–a8–b8–c8–c9 |
| b4 | b5 | b4–b5–b6–b7–a7–a8–b8–c8–c9 |
| b6 | b7 | b6–b7–a7–a8–b8–c8–c9 |
| a7 | a8 | a7–a8–b8–c8–c9 |
| b8 | c8 | b8–c8–c9 |

After the last c8 reply, A wins by a diagonal jump to c9. The verifier checks the full branch from the standard opening and tests the final destination against the pawn move rule. It checks each remaining wall choice on the exact layout at that decision point and uses the Stage 103 goal-component and pawn projection tests for route suffixes.

The one-wall seam family now has full-rule A win certificates for 80 of 82 layouts. The remaining early walls are V(b,4) and V(b,6). Multiwall seam arrivals outside the preceding certificates and the standard opening remain open.

```powershell
Set-Location '../ongoing'
& 'python' -B '110-verify-seam-vb5-west-detour.py'
```

[Checker](110-verify-seam-vb5-west-detour.py) · [Replay and exact full jump history](110-seam-vb5-west-detour-check.json)

