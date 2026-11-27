# Seven attacking walls require at least three verticals for a turn-16 win

Against the existing ten-wall opening defense, in either move order, a win by attacker turn 16 using exactly seven walls is impossible with one or two vertical walls. The one-vertical result is a counting proof. The two-vertical result uses 24 finite board checks after a complete reduction. A fixed-trace replay independently checks the search conclusion on those same 24 inputs, using the existing game engine.

## Count obstructions at the time of each first stop

Normalize the attacker to e1. The defending pawn stays on rank 9. A winning final diagonal needs the open rung directly ahead and gains just one rank. The guard closes e8–e9, so seven wall turns leave exactly eight upward moves and one lateral move, from e to d or f on some rank p from 1 through 8. The trace may use the final diagonal without a second lateral charge.

At every gap j from 2 through 8 other than p, the defender attempts to stop the attacker on first arrival. Its special immediate H(d,2) after an opening e2 also closes the rung if gap 2 is straight. Write x for the straight crossing file. Consider the two three-file strips with files (x−2,x−1,x) and (x,x+1,x+2), each restricted to rows j and j+1. In the left strip the defensive candidate covers x−1 and x. In the right strip it covers x and x+1. If a strip is untouched, the third rung and the lateral edges of both rows connect the endpoints of both deleted rungs. The placement is compatible, preserves both static routes, and closes x permanently. Thus **both strips must have an obstruction present at first arrival**. This combines the existing three-file bypass and timed-stop tests. [Corridor implementation](research-root-delay-16-corridors.mjs) · [Timed-stop test](research-root-timed-stops.mjs)

The two strips share only the rung x. An attacker horizontal wall covering x could only be placed *after* the straight crossing, hence cannot count as either obstruction. Every other horizontal contributes to at most one requirement, at its own gap. Each vertical can contribute to only one side of a gap and at most three successive gaps. The top guard can contribute at most once. No other earlier defender wall contributes at a straight gap. A successful defense at a straight gap already kills the trace, and any earlier stop at the lateral rank touches a different gap.

Let S be the number of straight gaps among 2 through 8 and v the number of attacker verticals. Counting with the guard even if the attacker supplied it gives the necessary inequality

    2S ≤ (7−v) + 3v + 1 = 8 + 2v.

Since S≥6, v=1 gives at most ten obstructions for twelve requirements. This also excludes v=0.

## Equality leaves 24 cases when v=2

Here both sides must equal twelve. The lateral rank cannot be 1 because that would give seven straight gaps. It cannot be 8 because the guard must contribute at a straight gap. For each p in 2 through 7 and each direction, exactly one guard is possible. If x=d at the top, the guard is H(e,8). If x=f, it is H(d,8). The attacker cannot have supplied it, since counting it twice would lose an incidence. Every vertical must hit three straight gaps and every horizontal must meet one requirement before its crossing. No obstruction can duplicate another on the same side at the same gap.

The supplied checker iterates those 12 traces, tests every unordered compatible pair of vertical slots, and keeps the 296 trace/pair choices with distinct required incidences and a compatible guard. For each unfilled side it assigns one compatible horizontal at that gap which hits the side and leaves x open. This accounts for all five attacking horizontals. It discards a choice if a defensive wall covering x is compatible and both endpoint pairs still have bypasses in the two rows with all chosen local walls installed. Those bypasses remain available under every earlier subset. Exactly **24** trace/layout pairs survive this test.

On each surviving trace, the only possible earlier successful defender placement besides the guard is a first stop at p covering e and leaving the lateral destination open. There is only one such slot. A successful extra stop after the lateral would close the exit and end the trace. The checker therefore superimposes the optional first stop, guard and all seven attacker walls. On this board it finds a straight gap and a compatible horizontal covering x for which A still reaches rank 9 from its square and B still reaches rank 1 from **both** guard endpoints. In the real prefix, every present wall is in this superimposed set. Both tested routes survive there, so the prescribed defense has a legal stop even if it prefers the other anchor. This certifies all 24 cases without enumerating wall orders.

As a cross-check the existing exact engine replayed each of the 24 fixed traces in both move orders, exploring attacker placement times and orders. Its 48 calls returned no winning history in 35,332 node visits. The static argument and replay share the board representation and the reduced candidate list.

## Scope and reproduction

The seven-wall mixed cases still open here have 3, 4, 5 or 6 verticals. The all-vertical case also remains outside this exclusion. The earlier result excludes all-horizontal attacks with four through seven walls. The general mixed cases with four through six total attacker walls remain open. [Earlier orientation bound](parallel-root16-orientation.md)

Run the first command for the geometric checks alone, or the second to include the short replay. Each uses one process with a 64 MiB JavaScript old-space limit and writes no output files. [Checker](parallel-root16-two-verticals.mjs)

```powershell
node --max-old-space-size=64 parallel-root16-two-verticals.mjs
node --max-old-space-size=64 parallel-root16-two-verticals.mjs --replay
```
