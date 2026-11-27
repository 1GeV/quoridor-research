# Stage 151. B’s last wall after b5 or c6

After the Stage 100 seam approach, suppose B has spent exactly three walls by half-turn 54. If A makes a legal move to b5 or c6 on half-turn 55 and B spends its last wall on half-turn 56, A forces a win by half-turn 81. A uses only pawn moves after the last placement.

The proof covers all compatible sets of four additional walls that preserve both players’ goal routes at the resulting pawn squares. B's square lies in the eleven-square projection reached in three ordinary steps from f4. This set overestimates B’s actual squares because the approach prevents early jumps and the walls only remove edges. The verifier filters that projection by goal connectivity.

Start the Stage 149 route selection at b5 or c6. If an actual wall cuts the prescribed route, take the corresponding child with one more tracked wall. At each reference node the checker accounts for every compatible cutter that preserves both goal routes for some projected B square. After four walls are known the layout is exact. A bounded pawn recurrence can also handle a reference node with three tracked walls by enumerating every compatible completion and checking both goal routes on the completed graph. B’s zero stock makes each of those checks a full-rule win certificate even though A retains walls.

The b5 and c6 trees have 22 and 32 reference nodes respectively. The recurrence checks 73 and 144 layout occurrences at their adaptive leaves, counting repeated occurrences separately. Across the trees it visits 427,341 bounded pawn recurrence states. A rank of at most 25 half-turns from the last wall proves the stated bound. B’s alternative pawn reply on half-turn 56 retains one wall and still needs separate coverage.

```powershell
Set-Location '../ongoing'
& 'python' -B '151-verify-seam-last-wall-transfer.py'
```

[Verifier](151-verify-seam-last-wall-transfer.py) · [Route trees and recurrence totals](151-seam-last-wall-transfer-check.json)
