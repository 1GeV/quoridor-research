# Stage 143. Extending the V(b,6) and H(a,7) repair

In the V(c,8) seam branch, consider the Stage 122 state after A plays b5 and B spends its third wall on half-turn 56. The stocks are (3,1) and it is A's turn. For 70 previously open triples containing V(b,6) and H(a,7), A wins by half-turn 81 for every B square in the Stage 122 projection that satisfies the current goal-route test, and against every legal continuation. This discharges all remaining immediate wall replies for 67 parent pairs. Together with Stage 126, coverage is now 2,442 of the 3,139 projected layouts with exactly two early B walls.

A places V(b,8). The checker establishes its legality for every eligible B square in each triple. It then enumerates each legal last-wall observation and every exact B pawn destination. In the pawn case B retains its wall. In the wall case B has exhausted its stock. The verifier checks Stage 112 route candidates on the actual board, adds three explicit routes around c5 and b6, and splits by the actual B square if a common route fails.

The late V(b,4) cut closes the direct b5–c5 course. The detour returns through b4, b3 and c3. If B is at d4, the detour may need adaptive pawn play. With B out of walls, the bounded pawn certificate checks every B pawn reply and an A pawn choice at each A turn. A rank of at most 23 half-turns suffices at the checked d4 leaves. This bound applies after the exchange in which A places V(b,8), giving the deadline 56 + 2 + 23 = 81. The wall case uses the exact fixed layout for this check.

The only remaining triple in the Stage 122 list containing both V(b,6) and H(a,7) has V(b,8) already placed. It needs a continuation from b5 with A to move and one B wall still available. A wall action and its subsequent B reply cannot simply be inserted into that history.

```powershell
Set-Location '../ongoing'
& 'python' -B '143-verify-seam-ha7-vb6-transfer.py'
```

[Verifier](143-verify-seam-ha7-vb6-transfer.py) · [Covered triples and remaining parent pairs](143-seam-ha7-vb6-transfer-check.json)
