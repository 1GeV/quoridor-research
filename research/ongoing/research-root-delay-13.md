# Thirteen-turn defense from the standard opening

Either player can prevent the opponent from winning on their first thirteen turns with at most seven walls. A forced win from the standard opening therefore takes at least 27 half-turns in the worst case for A and 28 for B. The perfect-play outcome remains open.

The defender uses the same back-row guard and six first-arrival wall attempts as the twelve-turn proof. When the guard is present and both wall placements ahead of the attacker are legal, the policy uses the one with the smaller file anchor. The policy otherwise follows the opening guard order and the back-row shuttle already checked in the twelve-turn proof.

## Reducing the candidate sets

Normalize the attacker to e1 and the defender to e9. Write k for the number of attacker's walls used before winning. With the defender on row 9, a winning attack must gain all eight ranks. Only a final diagonal through the defender can occur, and that move gains one rank. An attack that wins by turn 13 has at most 5−k lateral pawn moves before the final goal move. If k is at least six there are too few pawn moves. For k = 5 the attacker must stay on file e until the goal move. The installed guard excludes a goal move from e8. At k = 0 all six rank attempts force lateral moves.

Only attacker horizontal walls at gaps 2 through 7 and vertical walls touching either row of those six strips can affect the local checks. Suppose fewer than k attacker walls affect the strips. At k = 1 the six clean strips force six lateral moves. At k = 2 the attacker stays on b through h, and the one effective wall can spoil at most one gap. At k = 3 the attacker stays on c through g, and two effective walls can spoil at most three gaps by the counting argument from the twelve-turn proof. At k = 4 the attacker stays on d through f, and three effective walls can spoil at most four gaps. In each case the available lateral moves are insufficient.

It remains to consider k from 1 through 4 with every attacker wall in the strip material. Enumerate the compatible sets. For each gap and entry file, try both candidate defender walls on the two-row graph with all those attacker walls in the strip. A candidate is sufficient if the endpoints of both deleted edges remain connected. This sufficient condition still holds if some of the candidate attacker walls have yet to be placed, because removing walls retains the bypasses. Earlier defender walls occupy different gaps and leave the two-row graph and both placements unaffected. An attacker horizontal wall at the current gap is treated as allowing the attacker to avoid the test.

If the candidate test succeeds, the attacker cannot first cross the gap on its entry file. The dynamic program lets it choose any different exit file and pays only the absolute displacement, so it also permits some impossible routes. Getting from file e to the first entry on row 2 costs at least the lateral displacement. The final goal step requires the attacker to be off file e by the time it moves out of row 8. The relaxed calculation charges a final lateral move if necessary to meet this condition. A legal attack by turn 13 would survive these tests and yield a candidate wall set.

## Exact check

The exact Python checker uses an independent implementation of the two-pawn movement and route rules. It considers both normalized move orders for every retained wall set. Every attacker pawn action and every available attacker wall from the set is explored, with a prune only when the number of remaining pawn advances and required wall placements exceeds the turn budget. The defender's response is determined by the current position and does not depend on the candidate set. The search finds no win within thirteen turns.

| Attacker walls | Compatible sets | Sets retained | Exact states checked across both orders |
| --- | ---: | ---: | ---: |
| 1 | 112 | 8 | 15,970 |
| 2 | 6,070 | 14 | 23,826 |
| 3 | 212,124 | 160 | 198,204 |
| 4 | 5,374,091 | 1,193 | 1,001,688 |

The witness files store every retained set. In total, the exact stage checks 2,750 cases and expands 1,239,688 states. Reproduce from the ongoing directory with assertions enabled.

~~~powershell
$python = 'python'
foreach ($stock in 1..4) {
    & $python -B 'research-root-delay-13.py' $stock --samples 2000
    if ($LASTEXITCODE -ne 0) { throw "Candidate audit failed for stock $stock" }
}
& $python -B 'research-root-delay-13-exact.py' 1 2 3 4
~~~

[Twelve-turn proof](research-root-astra-rank-delay.md) · [Candidate audit](research-root-delay-13.py) · [Exact replay](research-root-delay-13-exact.py) · [Results](research-root-delay-13-exact-left.json)
