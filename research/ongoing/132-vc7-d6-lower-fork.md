# Stage 132. A protected approach and a blocked pawn crossing after V(c,5)

The only outstanding B reply at the Stage 131 d6 position is V(c,5) on half-turn 48. A is at d6, B is at c4, and both have four walls left. A can place V(d,5) on half-turn 49. A then reaches d5 on half-turn 51 and one of d4, d3 or c4 on half-turn 53 against every legal B continuation. The checker gives a legal destination for each of the 6,451 ordered pairs of B replies to the wall and to d5.

## Protection of the lower approach

After V(d,5), d6 has only d5 as an ordinary neighbor, and d5 has only d6 and d4. A wall cutting d6–d5 while A is at d6, or d5–d4 while A is at d6 or d5, would isolate A from row 9. B starts at c4, so B's first reply cannot occupy d5. A plays d5. If B is at d4 on A's next turn and d4–d3 is open, A jumps to d3. If that edge is blocked, A may take c4 diagonally. In every other case A can take d4.

To see why the diagonal survives, let the eastern region be files d–i in rows 3–8. Its only boundary edges on the reference board after V(d,5) are d3–c3 and d4–c4. Only the compatible slot V(c,3) can delete d4–c4, and it deletes both. With A still east, the wall would destroy A's required route. This reasoning remains valid after further wall deletions. The verifier independently checks the boundary, the compatible slot, and the exact pawn destinations.

## A legal defense against crossing in three pawn moves

From the exact position after V(c,5), replay the continuation below.

| Half-turn | Player | Action |
|---:|---|---|
| 49 | A | V(d,5) |
| 50 | B | V(b,4) |
| 51 | A | d5 |
| 52 | B | H(c,3) |
| 53 | A | d4 |
| 54 | B | H(c,4) |

B remains at c4. V(b,4) blocks the straight landing on b4. H(c,3) and H(c,4) close the diagonal landing edges from c4 to c3 and c5. After half-turn 54, A's pawn moves stay in the eastern region. In particular, a policy using V(d,5) followed only by pawn moves cannot guarantee entry to files a–c on its third pawn move. On the first two pawn turns in this defense, A must choose d5 and d4 to make progress by that deadline. Returning from d5 to d6 on the second pawn turn also misses the deadline.

A winning policy after V(c,5) still needs an adaptive exit or another first action. The full d6 position and the empty opening remain open.

```powershell
Set-Location '../ongoing'
& 'python' -B '132-verify-vc7-d6-lower-fork.py'
```

[Verifier](132-verify-vc7-d6-lower-fork.py) · [Counts and exact history](132-vc7-d6-lower-fork-check.json)

