# Stage 152. Transfer of the two-wall certificates to three early walls

Start at the exact Stage 100 seam and follow its approach to c5. Suppose B spends exactly three walls through half-turn 54. A forces a win by half-turn 91 in each of these cases.

- Neither V(b,4) nor V(b,5) is present. A plays b5.
- V(b,4) is present and H(c,5) is absent. A plays c6.
- Both H(a,7) and H(b,8) are present. A uses Stage 103.

Choose the third case first if it applies. In the other cases the chosen A move is legal. The checker establishes that the only two possible cutters of c5–b5 are V(b,4) and V(b,5). The cutters of c5–c6 are H(b,5) and H(c,5), and H(b,5) alone would already disconnect c5 from row 9. That wall cannot be present at a legal arrival. The eleven projected B squares are disjoint from b5, c6 and their reference neighbors.

If B uses its last wall after A's move, Stage 151 wins by half-turn 81. If B moves its pawn, the move is ordinary and the resulting B square belongs to the four-step projection used by Stage 113. Choose two of the three early walls so that neither chosen wall is H(a,7) or H(b,8). This is possible because the two guards are not both present. For the c6 case include V(b,4) in the selected pair. On that pair, removing the third wall preserves both goal routes. The edge from c5 to the selected A square remains open. Hence the pair appears in Stage 113 and receives the same A action.

The resulting layout, pawn squares, turn and reserves (3,1) agree with a position certified after the defender's immediate wall reply in the complete two-wall analysis. Use the observed B square as the initial B square on the two-wall reference for that reply. It is in the projected four-step set and satisfies the exact goal-component tests for the third placement. The certificates at that reply quantify over the whole eligible projection, so the transfer does not require a legal alternate history reaching that square. They win by half-turn 91.

The remaining three-early-wall obligations for this transfer have V(b,5), or have V(b,4) and H(c,5) together, with the Stage 103 case excluded. V(b,4) and V(b,5) cannot coexist. Stages 104–105 and 149 cover some of these layouts.

```powershell
Set-Location '../ongoing'
& 'python' -B '152-verify-seam-three-wall-transposition.py'
```

[Hypothesis checker](152-verify-seam-three-wall-transposition.py) · [Projection and layout classification](152-seam-three-wall-transposition-check.json) · [Two-wall coverage](148-seam-two-wall-complete.md)
