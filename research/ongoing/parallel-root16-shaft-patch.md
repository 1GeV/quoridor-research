# A back-row wall against the four-vertical edge attack

**Result.** The following modification preserves the established 15-turn defense in both move orders. It also excludes a win by turn 16 for every play using exactly the four walls V(a,1), V(a,3), V(a,5), V(a,7), and for every play using their h-boundary reflections. This includes arbitrary pawn moves and placement orders. The restricted-family coverage is computational. Safety after switching is a distance argument against arbitrary attacker actions and inventories.

## Rule

Normalize the attacker to e1. Follow the existing defense. After attacker turn t, beginning at t=7, test the following before the usual reply, provided the game is live, the attacker has spent at least three walls, the defender has a wall left, and its back-row guard is established.

If the attacker stands on file a, try H(a,8). On file i, try H(h,8). Require geometric compatibility and both players' static goal routes. On the resulting board measure d, the ordinary shortest path from the current attacker square to any square on rank 9. If t+d>16, place the wall and spend the subsequent defender turns shuttling on the protected back-row edge. Otherwise take the canonical reply. The test uses only the current position, stocks and turn count.

**Proof of preservation.** The guard protects its back-row shuttle against every future placement. Live attackers are below rank 9. Before the goal move they therefore cannot jump over a defender staying on rank 9. A final diagonal jump must first traverse an open rung to the defender's square, which is itself on rank 9. Truncate the jump there to obtain an ordinary goal path with at most one edge per attacker pawn turn. Future walls can only delete edges. Thus after the switch even an attacker that immediately changes strategy requires at least d more turns. Before a switch the existing 15-turn guarantee applies. In particular, any turn-16 victory over the modified defense would have to avoid the switch throughout and already beat the canonical policy. [Existing defense](research-root-delay-15.md)

## Recorded attack

On the supplied attacker-first trace the switch occurs immediately after V(a,5), attacker turn 10, with the pawn on a4. H(a,8) closes the top crossings on a and b. To reach rank 9 the attacker must gain five ranks and move at least two files sideways. There is a seven-step route via a7, b7, c7, c8, c9. The defender retains a goal route. Thus d=7 with six turns left, and the earliest possible arrival is turn 17. The mirrored attacker against the canonical guard H(d,8) has the same distance via g7. As an alternative on the exact original prefix, waiting through a6 on turn 12 and playing H(a,7) gives d=5 with four turns left. [Supplied witness](research-root-delay-16-four-1-24-timed.json)

## Why the turn threshold matters

Delaying the new test until turn 8 already loses. The attacker goes d1, c1, b1, a1, then places V(a,1), V(a,3), V(a,5), V(a,7) on consecutive turns 5–8. Before the fourth wall, H(a,8) is legal and forces ten more pawn moves from a1 with nine turns left. After the fourth wall, the attacker cannot leave file a on rows 1–8. H(a,8) would destroy its only route. The same reasoning prevents any subsequent stop across its forward rung. It then plays a2 through a9, winning on turn 16. The checker found and recorded this counterexample on both edges in both move orders. Consequently seven is the latest fixed activation threshold for this particular rule. [Recorded counterexamples](parallel-root16-shaft-patch.log)

## Finite check and limits

For each of the two four-wall sets and both normalized move orders, the checker explores all legal attacker pawn actions and remaining designated placements. Before a switch it reproduces the deterministic canonical reply, including guard choice, highest rank, extra stops and their tie-breaking. It cuts a search if the ordinary goal distance plus still-required placements exceeds the remaining turns, or a required placement is already incompatible. Switches are discharged immediately by the distance proof. The four exhaustive searches at threshold seven visited 902, 761, 882 and 761 distinct live states after pruning (3,306 total). They took 277 certified switch exits in total, counted per explored action. Zero winning traces survived. The checker uses the existing board and jump primitives and its own policy control and goal-distance computation.

A full 16-turn root bound for this modification remains open. The exhaustive count concerns attacks using exactly the specified four placements before winning. Other wall sets and subsets retain the inherited 15-turn guarantee. [Checker](parallel-root16-shaft-patch.mjs) · [Run log](parallel-root16-shaft-patch.log)

```powershell
node --max-old-space-size=96 parallel-root16-shaft-patch.mjs
```
