# Stage 113. Scheduling transfer for two early seam walls

Use the Stage 100 response to V(c,4). Suppose B places exactly two walls by half-turn 54. A is at c5 with the turn and stocks (3,2). The verifier checks 3,139 projected two-wall layouts. It selects a legal A move in 3,135 layouts such that A has a full-rule winning continuation after every immediate B pawn reply. In the 153 layouts with at least one west roof guard the prior Stage 105 certificate already handles every B reply.

## The scheduling argument

Let X and Y be the two B walls. B made four ordinary pawn moves through half-turn 54. The checker verifies that every projected defender square is outside the open neighbors of the selected A square for each of the three starting actions. Therefore a B pawn reply on half-turn 56 results in a square reachable in exactly five ordinary steps from f4 on the reference graph. For an actual B pawn reply, the new position still has both routes to the goal rows.

Compare the new position with the one in which B played only X through half-turn 54, made five ordinary pawn moves, and selected Y immediately after the same A action. The wall set, pawn squares, reserves and player to move agree. The earlier certificates cover all f4 five-step endpoints compatible with their reference graph and route tests, including the observed defender square in this comparison. A need not exhibit an alternative history reaching that endpoint. The earlier certificate explicitly quantifies over the projected set.

When c5–b5 remains open, choose A b5. At least one ordering of X and Y can be read from the b5 policy in Stages 107–109 and 112. When V(b,4) is present and c5–c6 remains open, use A c6 and the corresponding second-wall entry from Stage 111. When V(b,5) is present, use A H(a,8) if compatible and legal on the actual pair. The continuation comes from Stage 110. The cases already handled by Stage 105 are counted separately.

| Selected move or certificate | Projected layouts |
|---|---:|
| Stage 105 | 153 |
| b5 | 2,834 |
| c6 | 75 |
| H(a,8) | 73 |
| Outside this transfer | 4 |

The four exclusions are H(a,8) with V(b,5), H(c,5) with V(b,4), V(a,7) with V(b,5), and V(a,8) with V(b,5). Each has an exact reachable history in the replay. For the conditional rows, the proposed A move and the inherited continuation cover the immediate B pawn reply. A proof starting at c5 also needs to account for every legal immediate B wall. Stage 114 treats the four exclusions for pawn replies.

```powershell
Set-Location '../ongoing'
& 'python' -B '113-verify-seam-two-wall-pawn-transfer.py'
```

The checker replays the prefix and reconstructs the geometry and the policy slices. Replay of the referenced certificates is available under the preceding stages.

[Checker](113-verify-seam-two-wall-pawn-transfer.py) · [Layout audit and exact histories](113-seam-two-wall-pawn-transfer-check.json)

