# The west approach and a deferred wall repair

Change the Stage 56 history at half-turns 15 and 17. A moves to d7 and c7, respectively. B still places H(f,8) and H(h,8). After half-turn 18, A is at c7, B is at d3, and the walls are H(d,2), H(d,8), H(f,8), H(h,8). A has nine walls and B has seven. Use standard wall legality and pawn jumps. The verifier checks reachability from the empty 9×9 board.

**All-replies win from c7/d4.** After A H(b,2) and B d4 on half-turns 19–20, A wins by half-turn 29 against any legal B continuation. A needs at most one further wall. After A H(a,7) on 19 instead, either B d4 or B e3 on 20 gives an all-replies A win by half-turn 27 with pawn moves alone.

## Entering c8 before repairing the route

From c7/d4 after H(b,2), step to c8. B is too far away to occupy c9 or finish on the reply. The only compatible cut of c8–c9 is H(b,8). If B makes any other reply, step to c9 and win.

If B places H(b,8), A installs H(a,7), then takes c8–b8–a8–a9. After the repair, the roof has only the a8–a9 entrance and the H(a,7) wall blocks both entries from row 7 to the a8–b8 pocket. Each suffix edge separates its starting vertex from the goal row if deleted. Therefore each next step survives all legal later walls. The verifier checks the exact repair legality for both pawns, and tests each suffix edge by removing it and running a reachability check.

B spends one turn on H(b,8) and receives at most three further replies. At the start of those replies its row is at most 4, 5 and 6 respectively. A is on row 8 throughout, so B cannot jump and cannot occupy the suffix. B's initial ordinary distance is five. Wall deletions cannot shorten it. This proves the four pawn actions and at most one repair wall suffice.

If H(a,7) is already present, the same analysis gives a four-pawn-action finish. In the four-action case B spends one of the three replies on H(b,8), so B can finish only if its initial ordinary distance is at most two. The d4 and e3 starts after A H(a,7) on 19 have distances four and three.

## Exact frontiers

A H(b,2) on half-turn 19 leaves 115 legal B replies on 20. The above policy covers 106 wall replies and the pawn replies c3 and d4. For a first wall which makes H(b,8) unavailable, A finishes immediately after entering c8. For the first wall H(a,7), the repair is already in place. For each other covered wall the verifier checks the repair in the precise layout reached after the sole dangerous reply. All 108 wins cover every later legal B reply and finish by 29.

The seven unresolved replies to H(b,2) are e3, H(b,7), H(b,8), H(c,7), V(a,7), V(a,8), and V(b,7). They affect the clock, the entrance, or the repair. The first upper wall alternatives at half-turns 14, 16, and 18 are separate opening obligations.

There is a precise obstruction to preplacing the repair at c7/d4. If A plays H(a,7) on 21, then 112 of B's 113 legal replies admit the four-pawn-action certificate. B's remaining reply H(c,7) cuts the entrance to c8. It permits a counter-race against all pawn-only A continuations, using d4–e4–f4–f3–f2–f1. The checker propagates the exact A pawn moves, including jumps, for each of the five defender steps. The numbers of distinct A positions are 3, 6, 10, 15 and 19. The fixed B step is legal against each position and none is on row 9. A wall response after that cut remains open. Entering c8 before placing H(a,7) avoids the obstruction at its parent.

[Replay](79-verify-west-approach.py) · [Replay output](79-west-approach-check.json) · [Stage 75 goal bottlenecks](75-funneling-wall.md)

