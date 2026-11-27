# Stage 105 — Two-wall seam arrivals when a roof guard is unavailable

Use the Stage 100 approach. Suppose B spent exactly two walls in the six turns through half-turn 54, with at least one of H(a,7) and H(b,8) among them. Then A wins by half-turn 79.

If both guards are present, apply Stage 103. Otherwise the verifier classifies the layouts in which A's missing guard may be illegal. It checks 76 possible second wall slots for each present guard, using all fifteen projected B squares after four pawn steps. The test includes an ordinary goal route for each pawn in the layout with the prospective guard added.

| Present guard | Second wall preventing the other guard in the exact replay | A's direct route | Half-turns from A to move |
|---|---|---|---:|
| H(a,7) | H(a,8), V(a,8), V(b,7), or V(b,8) | c5–c6–c7–c8–c9 | 7 |
| H(b,8) | H(b,7), H(c,7), V(a,8), or V(b,7) | c5–b5–b6–b7–a7–a8–a9 | 11 |

The replay includes a legal standard-opening history for each of the eight walls. In all other one-guard two-wall layouts the missing guard is legal at every projected position with valid goal connectivity. Stage 104 applies there.

## Additional hidden walls

The two fallback routes also work with three or four B walls spent through half-turn 54 under the following conditions. For the H(a,7) row, require that H(c,5) be absent. For the H(b,8) row, require that V(b,4) and V(b,5) both be absent. The checker keeps the displayed guard and blocker and projects away any other already played wall. It rules out every route cutter still possible on the actual board by checking goal connectivity at c5. It then verifies that each future placement cutting a remaining route edge is illegal whenever B still has walls. The one- and two-edge defender projection checks pawn interference and goal arrival. Across the eight layouts, the three pawn-step counts give 264 projected cases.

This leaves three parts of the seam frontier. There may be no guard present. A single guard may be present with three or four B walls spent and no individually blocking wall. Finally, a listed blocker and an additional early cut can jointly defeat the displayed fallback. The broader V(c,7) frontier and the opening remain open.

```powershell
Set-Location '../ongoing'
& 'python' -B '105-verify-seam-two-wall-guard-classification.py'
```

[Checker](105-verify-seam-two-wall-guard-classification.py) · [Replay data](105-seam-two-wall-guard-classification-check.json)

