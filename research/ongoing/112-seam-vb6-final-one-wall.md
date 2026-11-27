# Stage 112 — Every seam arrival with at most one early B wall

Start from the exact Stage 99 V(c,8) history after B plays V(c,4) on half-turn 42. A places V(d,3) and plays d4, d3, c3, c4, c5. For every legal B history through half-turn 54 in which B places at most one wall after V(d,3), A wins by half-turn 79 against every subsequent legal B action.

The suffix for zero walls is Stage 106. For exactly one wall, Stage 107 verifies 75 of the 82 projected layouts. Later stages cover the other seven.

| Stage | Additional early B walls covered |
|---|---|
| 108 | H(d,7), V(d,5), V(d,6) |
| 109 | H(d,5) |
| 110 | V(b,5) |
| 111 | V(b,4) |
| 112 | V(b,6) |

## The V(b,6) continuation

A plays b5 on half-turn 55. Stage 107 handles every B reply except H(a,7). After H(a,7), A places H(c,3) if B is at d3, and V(b,8) otherwise. The verifier checks 143 wall or grouped pawn observations after these placements across the two cases. Each continuation is a checked ordinary route with at most one optional A wall. When a single plan fails the grouped pawn test, the policy reads the exact defender square and verifies the resulting smaller branches.

After V(b,8) and B V(b,4), with B at d5, A uses b5–b4–b3–c3–c4–c5–c6–c7–c8–c9. The full two-edge relaxation allows a diagonal here that the straight-jump priority excludes. The checker uses the Stage 91 projection on the exact layout for this route. It includes ordinary moves, straight jumps and any diagonals that future walls could enable. The replay includes reachable examples with B at d3 and at d5. The H(a,7) repair finishes by half-turn 75, and the earlier Stage 107 branches fit the same deadline.

The V(c,4) branch still requires continuations for uncovered arrivals with two or more early B walls. The quantified results of Stages 103–105 cover some of those layouts. Earlier d5 replies and the standard opening remain open.

```powershell
Set-Location '../ongoing'
& 'python' -B '112-verify-seam-vb6-final-one-wall.py'
```

The command verifies the stored certificate. The `--generate` option regenerates it with a bounded route family. The aggregate statement uses the linked certificates in the stage index.

[Checker](112-verify-seam-vb6-final-one-wall.py) · [Certificate and exact histories](112-seam-vb6-final-one-wall-check.json) · [Stage index](INDEX.md)

