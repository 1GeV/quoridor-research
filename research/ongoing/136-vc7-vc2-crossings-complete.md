# Stage 136. All west crossings after V(c,2)

Use the Stage 135 hypotheses. From the two remaining exact positions, A forces entry to files a–c against every legal B continuation. Starting at d3 with B at d4 and stocks (3,2), the bound is fifteen A actions with H(c,3) present and nineteen with H(d,3) present. With Stage 135, all 80 immediate obstructions due to V(c,2) admit a finite west crossing.

The checker verifies the following additional geometric fact on both exact layouts. The east has only d4–c4 as a boundary edge. The neighbors of d4 are c4, e4 and d5. The connected part accessible from d5 without crossing d4 consists of d5 and d6. Consequently e4–d4 is also protected whenever A occupies e4. In that position A can jump straight to c4 if B occupies d4, or step to d4 and cross on the next turn by the Stage 135 argument. The two-action rule requires B to be on row 3 or above so that B cannot reach row 1 in the intervening reply.

Outside those geometric conclusions, the verifier selects an A pawn move from a finite-horizon proof on the current wall graph. It checks every actual B reply. A B pawn move leaves the graph fixed and decreases the available pawn horizon below the rank returned for the previous node. A B wall consumes reserve and resets the fixed-board horizon to fourteen. The lexicographic pair consisting of B's wall reserve and the available pawn horizon decreases in each recursive call. If B has no remaining walls, the fixed-board proof already accounts for every B action. The checker evaluates 189,429 cases of the rank calculation and reports the maximum number of A actions to cross.

The crossing proof ends on the first legal A arrival in files a–c. The next obligation is a winning continuation from those arrival states, together with the corresponding finishes for earlier unobstructed crossings. The standard opening remains open.

```powershell
Set-Location '../ongoing'
& 'python' -B '136-verify-vc7-vc2-crossings-complete.py'
```

[Verifier](136-verify-vc7-vc2-crossings-complete.py) · [Exact histories and bounds](136-vc7-vc2-crossings-complete-check.json)

