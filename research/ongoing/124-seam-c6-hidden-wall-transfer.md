# Stage 124. One hidden wall after c6

In Stage 113, 75 projected two-wall layouts prescribe c6 because V(b,4) has closed c5–b5. This checker accounts for the immediate third B wall in 66 of those layouts. Use Stage 113 for the immediate pawn reply. The new wall continuations finish within seventeen half-turns of the arrival at c5.

The reference board contains V(b,4). The defender projection starts after four pawn moves from f4. For each wall on the first B turn after c6, replay the corresponding Stage 111 choices with this defender projection. All 5,884 reference leaves pass. Each leaf has an ordinary route, possibly after one A wall.

For an actual third wall, either of the two walls besides V(b,4) can serve as the visible first reply. The other wall is hidden. The actual board and defender projection depend only on the three wall slots. The checker protects the second A pawn move, or verifies exact legality of the second A wall for every possible defender square. It skips reference B placements that conflict with the hidden wall. At a leaf it checks that the ordinary route is open and checks both goal components for any A placement. A wall that is already present can be omitted because the reference continuation covers a stay at every current B square. The branch-specific counts include 5,586 immediate third-wall observations and identify nineteen unresolved triples.

```powershell
Set-Location '../ongoing'
& 'python' -B '124-verify-seam-c6-hidden-wall-transfer.py'
```

[Checker](124-verify-seam-c6-hidden-wall-transfer.py) · [Audit](124-seam-c6-hidden-wall-transfer-check.json)

