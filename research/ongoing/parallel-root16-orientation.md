# A turn-16 attack needs a vertical wall

Against the existing ten-wall defense from the empty standard opening, in either move order, an attacker winning by its sixteenth turn with four through seven wall placements must have placed a vertical wall. With seven placements including exactly one vertical wall, that wall must touch **three consecutive gaps crossed without a lateral move** among gaps 2 through 8. Its anchor rank is therefore 3 through 7. The other six placements are horizontal. The argument allows the attacker to choose all placement times adaptively.

Normalize the attacker to e1 and the goal to rank 9. Gap j lies between ranks j and j+1. For each j from 2 to 8 consider the interval from first arrival on rank j through first crossing of gap j. Call the gap straight if the interval contains no ordinary lateral pawn step. These intervals have disjoint moves. On the final diagonal the crossing file is the file of the open rung leading to the defending pawn. The defender stays on rank 9, so there are no earlier jumps. With k attacking walls there are at most 8−k lateral steps and at least k−1 straight gaps. The guard is H(d,8) or H(e,8). The opening exception after e2 still makes the first stop at gap 2. [Defense and timing](research-root-delay-14-exact.mjs)

## Counting horizontal walls at straight gaps

Suppose no final attacker vertical wall cuts a lateral edge of either row of a straight gap. Both rows are then intact horizontally. Any geometrically compatible horizontal placement there preserves both static routes. Indeed after placing it an even number of the nine rungs are blocked, leaving at least one rung. Both endpoints of each deleted edge can reach each other by that rung and the two intact rows.

Write x for the file on first arrival. Its rung must remain open for a straight crossing. When the defense first attempts to cover x, **each immediate neighbor of x must already have a blocked rung**. Otherwise the pair comprising x and that neighbor is a legal stop and the policy closes x. The special direct H(d,2) after an opening e2 also precludes a straight crossing there. At an interior x the two neighbors must be covered by two distinct horizontal walls at that gap, since one length-two wall cannot span both neighbors. Before first arrival the only possible defender wall at the gap is the top guard.

Let v be the number of attacking vertical walls and D the number of straight gaps whose two-row strips are touched by any of them. If the pawn stays off the outer files through the final rung, the count gives

    2(k−1−D) ≤ k−v+1.

The right side counts every attacker horizontal wall plus at most one guard. This bound remains valid if the attacker supplied the guard. Later placements only inflate the available count. For k≥5 the lateral budget is at most three, so every crossing file is interior. Setting v=0 is impossible for k≥4 whenever the crossings are interior. For k=7, v=1 gives D≥3. A vertical wall touches at most three strips, centered at consecutive gaps. Thus all three must occur and be straight.

## The four-wall boundary case

Only k=4 can reach file a or i before the final rung. Reaching it takes exactly four lateral moves, all outward, plus the eight upward moves. A retreat is impossible within sixteen turns. A change of file caused only by the terminal diagonal does not affect the preceding straight-gap count.

Suppose all four attacker walls are horizontal. Every straight gap requires at least one of them. For an interior file the two blocking walls can include at most one guard. At a boundary file the one inner neighbor is b or h, outside either guard. Let n count the distinct ranks among 2 through 8 on which a lateral step occurs. If n≤2, at least five gaps are straight, already requiring five attacker walls.

If n≥3, the defense cannot spend both extra placements on this trace. Every successful extra stop follows a lateral step and closes the current rung, requiring a **later** lateral step on that same rank. At a rank with m lateral moves there are at most m−1 such placements. Summing gives at most 4−n≤1. This counts successful placements only, as in the policy.

Now take any rank j from 2 through 8 with a lateral move. Except at j=2 (allowing delayed guard setup), the defender attempts an extra stop immediately after the last lateral step, since an allowance remains. If the exit file x is interior, the pair x and its next outward neighbor exists. The x rung must be open. Earlier defensive stops at this gap were centered on pawn files strictly farther inward, so none covers the outward neighbor. The guard cannot cover that neighbor either, since it is at least two files from e. Hence an attacker horizontal wall must already cover the outward neighbor or the stop would be legal. Only the rank on which the pawn reaches the boundary can have both a lateral step and a boundary exit. Across the seven gaps, at most this rank and rank 2 escape the charge. Five distinct gaps again require attacker horizontals, contradicting the stock of four.

The bounded checker visits all 235 open-file and horizontal-layout pairs on one gap. It also checks the count over all 330 multisets of four lateral ranks, with outward direction tested both ways in the extra-stop case. The remaining mixed-orientation attacks are open. [Checker](parallel-root16-orientation.py)

```powershell
& 'python' -B parallel-root16-orientation.py
```
