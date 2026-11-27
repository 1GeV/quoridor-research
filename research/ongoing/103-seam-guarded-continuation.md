# Stage 103 — The west roof pair with arbitrary extra approach walls

Start with the exact Stage 99 V(c,8) history after B replies V(c,4) on half-turn 42. A places V(d,3), then plays d4, d3, c3, c4, c5. For **every** legal B continuation to half-turn 54 containing both H(a,7) and H(b,8) since the V(d,3) repair, A wins by half-turn 77 against **every** subsequent legal B action. A uses only pawn moves after the repair. B can place either guard on half-turn 54, and can spend any remaining walls before or after c5.

Select a row using B's walls present after half-turn 54. The bounds count half-turns from A to move at that point.

| Additional walls present | A's route | Bound |
|---|---|---:|
| No H(c,5) | c5–c6–c7–c8–b8–a8–a9 | 11 |
| H(c,5), neither V(b,4) nor V(b,5) | c5–b5–b6–b7–c7–c8–b8–a8–a9 | 15 |
| H(c,5) and V(b,4) | c5–c4–c3–b3–b4–b5–b6–b7–c7–c8–b8–a8–a9 | 23 |
| H(c,5) and V(b,5) | c5–c4–b4–b5–b6–b7–c7–c8–b8–a8–a9 | 19 |

## Proof and verification

The checker replays the standard opening history through V(d,3). It reproves the forced Stage 100 approach by testing every compatible cut of the remaining route against the required goal components. After each B turn, the possible squares are enlarged by a stay and by every ordinary edge or two-edge path via A's square in the reference graph. The two-edge relaxation includes wall-enabled diagonals by allowing both straight and diagonal paths regardless of straight-jump priority. At the start of each of the six B turns through half-turn 54, the checker establishes that B cannot be next to A by an open edge. Thus each of B's non-wall actions was one ordinary step. With four B walls available after V(d,3), and at least two spent on the pair, B made exactly two, three, or four pawn steps from f4. Those steps lie in the reference graph. B's remaining stock equals its number of pawn steps minus two.

For each table row, the checker puts the roof pair and the listed present walls into a reference layout and builds the layer of possible B squares for each applicable pawn-step count. The layers have 7, 11, and 15 squares for two, three, and four steps. They may include unattainable combinations of squares and layouts. The final two table rows each require four B walls and therefore have no hidden walls or further B walls.

The following two tests establish the full quantifier over extra walls.

1. For each compatible wall of the reference layout cutting the selected route, skip it only if the table row excludes it. Install the wall alone on the reference and compute the two goal components. Either c5 is outside A's goal component or all projected B squares are outside B's goal component. The actual board has no extra edges. A wall present on the actual board would therefore contradict the legal position's current route connectivity. This proves that every route edge is open at the initial A turn.
2. After each prescribed A step, apply the same goal-component test for every compatible wall that cuts the remaining route, now using A's current square and the current defender layer. Skip the wall test when B has no walls left. Enlarge the defender layer by stays, ordinary steps and any two-edge path through A, on the fixed reference layout. The next A destination is outside the enlarged layer, which also avoids B's goal row. The route remains open by induction and the ordinary pawn moves remain legal. A ends play on entering a9.

The verification covers 65 combinations of route row, pawn-step count, and projected defender square. The JSON lists the exact opening prefix, one legal history realizing each case, the cut tests and the successive projected layers. Run the checker with assertions enabled.

```powershell
Set-Location '../ongoing'
& 'python' -B '103-verify-seam-guarded-continuation.py'
```

The V(c,4) reply still requires a policy when one or both roof guards are absent after half-turn 54. Earlier replies at d5, the broader V(c,7)/V(c,8) branches and the empty opening remain open.

[Checker](103-verify-seam-guarded-continuation.py) · [Replay data](103-seam-guarded-continuation-check.json)

