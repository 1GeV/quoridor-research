# Stage 150. Full coverage with four early seam walls

Start at the exact Stage 100 position after A places V(d,3) on half-turn 43. A follows d4, d3, c3, c4, c5. For every legal B history that spends four walls in its six replies through half-turn 54, A forces a win by half-turn 77. A uses only pawn moves from c5. The stocks at c5 are (3,0).

The proof begins with the empty tracked wall set and uses the Stage 149 argument. There are seven projected B squares from two ordinary steps from f4. On each reference board the certificate specifies a route and computes the early walls that may legally cut it. If the actual early layout contains a listed cutter, A uses the corresponding child with that wall added to the tracked set. After finitely many such choices the selected route works on the actual board, or the policy reaches one of the three fully specified layouts below.

| Four early B walls | B pawn projection | Half-turns remaining |
| --- | ---: | ---: |
| H(a,7), H(b,8), H(c,5), V(b,4) | 7 | 23 |
| H(a,8), H(b,7), H(c,5), V(b,4) | 7 | 23 |
| H(a,8), H(b,7), V(b,4), V(b,6) | 7 | 23 |

All four early placements are known in these three layouts and B's stock is zero. The checker evaluates the bounded pawn recurrence on the exact board. Each nonterminal A state requires a legal pawn move to a lower bound. Each nonterminal B state requires every legal pawn move to a lower bound. An A goal ends the recursion with success. An earlier B goal or expiration of the horizon rejects the branch. This rule verifies a bound of 23 half-turns for every projected square in each displayed layout. The replay also checks one standard-opening witness for each layout with B at f4 when A resumes at c5.

The complete certificate visits 51 reference nodes and checks 4,969 pawn recurrence states in the three adaptive leaves. Together with the other seam stages, this leaves exactly three early B walls as the outstanding wall-count case for this approach. It also leaves the game before the Stage 100 entry open.

```powershell
Set-Location '../ongoing'
& 'python' -B '150-verify-seam-four-early-walls.py'
```

[Verifier](150-verify-seam-four-early-walls.py) · [Routes, cutter lists and exact histories](150-seam-four-early-walls-check.json)
