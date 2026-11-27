# Twelve-turn defense from the standard empty opening

Either player, as defender, can prevent the opponent from winning on their first twelve turns while spending at most seven walls. Thus a forced win for A requires at least 25 half-turns in the worst case, and one for B requires at least 26. Stage 11 gave 21 and 22. This finite-horizon bound leaves all three perfect-play outcomes open.

Normalize by reflecting the ranks if necessary so the attacker starts at e1 and aims for rank 9. The defender starts at e9. Denote the gap between ranks j and j+1 by j. A horizontal wall deletes the two rungs of this gap on its two files.

## Staying on rank 9

Establish either H(d,8) or H(e,8). Each closes e8–e9 and permanently protects the lateral edge on rank 9 between its own two files. Only the vertical wall crossing the installed horizontal wall could delete that edge. The defender can therefore spend any otherwise unused turn walking back and forth on rank 9. Both ends are unoccupied by the attacker throughout live play.

A defender moving first installs H(d,8) immediately. A defender moving second installs either available guard after the attacker's first move, with one exception. If the attacker opens e2, reply H(d,2) immediately and establish the guard on the next turn. The attacker cannot reach rank 3 before that next turn. If the attacker has supplied a guard, start walking on its protected edge instead. The accompanying checker tests all 128 opening walls, the three opening pawn moves, and all 127 legal second actions in the e2 exception. It checks both static goal routes for each required placement.

## Six opportunities to force a lateral move

For each j from 2 to 7, act immediately upon the attacker's first arrival on rank j, say at file x. Place a legal horizontal wall covering file x at gap j if possible. If the rung is already closed or neither placement is legal, use the protected back-row move. The opening H(d,2) counts as the rank-2 response. The policy spends at most one guard and six further walls. No earlier defender wall affects the two-row graph on ranks j and j+1 or conflicts with a new horizontal placement there.

A successful placement forces a lateral move before the attacker first reaches rank j+1, since the edge directly ahead remains closed. These six time intervals are disjoint. Until reaching rank 8 the attacker cannot be adjacent to the defender. The only possible jump onto the goal rank from below is a diagonal through the defender on rank 9, and it gains just one rank. Thus a win by turn 12 with k attacker walls allows at most 4−k purely lateral pawn moves before arrival. The same budget bounds displacement from file e throughout the six intervals.

## Legality in a two-row strip

If after deleting the two rungs of a candidate horizontal wall the endpoints of each deleted rung remain connected inside the strip, the placement preserves all global connected components. Every path that used a deleted rung has a replacement. Together with geometric compatibility, this certifies both static goal routes, wherever the pawns are.

Assume no attacker horizontal wall lies at gap j. Only vertical walls touching rank j or j+1 affect the strip. The following sufficient conditions guarantee a legal placement covering x.

- With no such vertical wall, take any consecutive pair containing x. The two rows stay connected via another rung.
- With one such wall and x on c through g, partition the files at its boundary. The side containing x has at least three files. Delete two consecutive rungs on this side including x. A third rung and the two lateral rows on that side bypass both deletions.
- With one such wall touching just one of the rows and x on b through h, choose two consecutive files including x so that each segment of the split row keeps at least one rung. If x is in a segment of length at least three, take both files there. If it lies in a two-file end segment, x is the inner file and can be paired across the split. A one-file end segment cannot contain x. The other row is intact and connects the surviving rungs. The vertical slot is centered at a different gap, so this last choice is compatible even when the new wall spans the split.

The checker independently verifies these cases by testing both candidate walls and finding endpoint paths after deletion. Translation to one representative strip gives 161 file/obstruction cases.

## Counting the failed placements

Suppose a win occurs by turn 12. Count all k attacker placements up to that win, even those made after a particular gap was crossed. Including later obstructions only weakens the lower bound.

| Attacker walls k | Lateral moves affordable | Successful placements guaranteed among six |
|---|---:|---:|
| 0 | 4 | 6 |
| 1 | 3 | 5 |
| 2 | 2 | 3 |
| 3 | 1 | 2 |

For k=1 the attacker stays on b through h before rank 8. A horizontal wall can spoil only its own gap. A vertical wall can spoil only the gap at its own center, since its other affected strips have just one split row.

For k=2 or 3 the attacker stays on c through g. Assign two marks to a gap for each attacker horizontal wall there and one mark for each attacker vertical wall touching either row of its strip. Every failed placement needs at least two marks by the strip lemma. Each horizontal wall supplies at most two marks over all gaps. Each vertical wall supplies at most three, because its two rows touch only three gaps. The number of failures is at most floor(3k/2), giving the last two rows of the table. In every row the forced lateral moves exceed the budget.

For k=4 all eight available pawn moves must increase rank. The attacker must follow file e through e8, and the guard closes the first edge of any forward step or goal-row jump there. For k≥5 fewer than eight pawn moves are available. This proves the bound against all legal histories.

## Reproduction

From the ongoing directory run the following command. It uses Python's standard library, one process, and no game-tree search beyond the guard opening.

```powershell
& 'python' -B research-root-astra-rank-delay.py
```
