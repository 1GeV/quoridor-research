# Earliest forced victory at the standard root

For the standard empty 9×9 opening with each player holding ten walls, either player has a strategy to prevent the other player from reaching the goal row during that player's first ten turns. If the first player has a forced win, its worst-case length is at least 21 half-turns. If the second player has a forced win, its worst-case length is at least 22 half-turns. The players' defenses may use different opening moves.

## Proof

Use the attacker-normalized coordinates of Stage 10. The attacker starts at e1 and aims for row 9. The defender starts at e9. To defend as the original second player, begin with no wall. To defend as the original first player, flip rows and place V(a,1) in normalized coordinates before the attacker moves. In standard coordinates this first move is V(a,8). It preserves both central paths. Let e be the number of preliminary walls, either zero or one.

Follow the strategy of Stage 10. The defender can execute up to nine more wall placements with the remaining ten-minus-e walls. The checker validates the early placements in both layouts. With the preliminary wall, it checks 128, 381 and 10 distinct pre-placement states for the three critical turns. The additional wall belongs to the collection of 24 vertical waiting walls, so it spoils exactly itself.

If no waiting wall is available for the first time just after the attacker's jth turn, with j≤9, let k be the attacker wall count at that point. Before then, the defender has placed c critical horizontal walls and j−1−c further vertical waiting walls. Stage 10 gives

    24 ≤ e + 3k + min(3c,7) + j−1−c ≤ 3k+j+4.

For k≤3 the last upper bound is at most 22. For k=4, the bound requires j≥8, so j+k≥12. For k≥5, the fact j≥k gives j+k≥10.

Up to the defender's first possible pawn move, the defender has remained at e9. The cases with a final attacker wall count at most three use the identical barriers and crossing count of Stage 10. In cases with more walls, an attacker cannot reach the goal in ten turns while the defender stays at e9. It would need at least eight pawn moves that increase its row.

Suppose the defender first leaves the waiting strategy after attacker turn j. At the end of attacker turn j, the attacker has had at most j−k pawn moves and is in row at most 1+j−k. It has had no jump. Until they can jump, each pawn changes its row by at most one per pawn move. If they have made no jumps since the switch, then just before defender turn t≥j their difference in rows, defender minus attacker, is at least 8−2t+j+k. Immediately after the defender's ordinary move or wall at turn t, the row difference is at least 7−2t+j+k. A gap of at least two at the start of a turn excludes all jumps.

- If k=4, the lower bounds before and after the defender's turn are at least two for every j≤t≤8. The induction excludes jumps through the attacker's ninth turn. If j=9, the attacker had no jump through its ninth turn because the defender was still at e9. With at most six pawn moves and at most one jump, the attacker covers at most seven rows by its tenth turn.
- If k≥5, the lower bounds before and after the defender's turn are at least two for every j≤t≤7. If j≥8 the defender is still at e9 through attacker turn eight. The attacker therefore has at most two jumps, on turns nine and ten. Its at most five pawn moves cover at most seven rows.

A must cover eight rows to win. This completes both defenses. The two defenses establish finite-horizon safety. A proof of indefinite safety still requires a policy on their nonterminal continuations or a different strategy from the root.

[Stage 10 geometry and strategy](10-ten-turn-opening-delay.md) · [Finite geometry checker](11-verify-two-sided-delay.py) · [Checker output](11-two-sided-delay-check.json)
