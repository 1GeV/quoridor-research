# Stage 119. Legality of V(b,8) after H(a,7)

Use the Stage 100 approach and exactly two B walls through half-turn 54. For each of the 1,333 projected wall pairs listed in the audit, A plays b5 and wins by half-turn 79 against every legal continuation. The immediate wall branch wins by half-turn 71. Stage 113 supplies the pawn-reply policy.

## Detouring a corner excursion

With H(a,7) already present, let $P$ be the four squares a8, a9, b8 and b9. The only possible edges from $P$ to its complement are b8–c8 and b9–c9. V(b,8) deletes both. Whenever V(b,8) is compatible with the actual layout, c8–c9 is open. A wall closing that edge would either conflict with the reference roof or cross V(b,8).

Suppose A is at b5 and B is at one of the fifteen projected defender squares. Both pawns are outside $P$, and no B goal square lies in $P$. Take B's current ordinary goal path and replace each excursion through $P$ by an empty walk or the edge c8–c9 between its external endpoints. A's current path to row 9 can be treated the same way if it ends outside $P$. If it enters $P$ to reach its goal, stop at the first attempted entry. The external endpoint is c8 or c9, so A can finish the new graph path at c9. Thus the compatible V(b,8) placement preserves both required routes for all represented actual positions, regardless of the other early walls.

## Branch-specific checks

The verifier reconstructs the Stage 118 reference reply menu and replays each leaf. For a candidate pair of early walls it discards an observed B wall whenever the pair conflicts with that observation. For each remaining leaf, the pair must avoid that leaf's ordinary route and its own placement detours and must be compatible with its own placement. An early placement can therefore intersect a leaf's required edges if a previous observed B wall on that branch conflicts with the early placement. At the internal V(b,8) node the corner argument replaces the union of individual goal-path witnesses.

The resulting audit covers 1,333 of the 2,834 layouts using b5 in Stage 113, including all 470 pairs in Stage 118. The recorded failures identify the first failed sufficient test for each remaining pair. Stages 105 and 117 cover another 157 projected layouts disjoint from this family.

```powershell
Set-Location '../ongoing'
& 'python' -B '118-verify-seam-hidden-wall-family.py'
& 'python' -B '119-verify-seam-pocket-transfer.py'
```

[Checker](119-verify-seam-pocket-transfer.py) · [Replay and covered pairs](119-seam-pocket-transfer-check.json)

