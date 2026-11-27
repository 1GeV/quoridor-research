# Fourteen-turn defense from the standard opening

Either player can prevent a goal on the opponent's first fourteen turns while using at most eight walls. A forced win on the standard board would take at least 29 half-turns for A and 30 for B in the worst case. The outcome under perfect play remains open.

Use the thirteen-turn strategy. It establishes a guard at H(d,8) or H(e,8) and shuttles the defending pawn on the protected back-row edge. When the attacker first reaches a rank from 2 through 8, the defender tries a legal horizontal wall that closes the rung ahead. If there are two choices, use the smaller file anchor. The only delayed guard is in the two-move opening beginning with A:e2, B:H(d,2). The details of this opening, including cases where an attacker wall supplies the guard, are checked in the thirteen-turn proof.

## Reducing the wall sets

Normalize the attacker to e1. It needs eight pawn advances to reach row 9. With the defending pawn on row 9, there is no jump before the terminal move. A final diagonal requires an open edge from the attacking pawn toward row 9 and increases its rank by one. The attacker can spend at most 6−k turns on lateral moves if it places k walls. At k ≥ 7 the eight advances are impossible. At k = 6 there is no room to leave the e-file, where the guard stops the goal move. At k = 0 the seven stop attempts each force a lateral move. Even on the last strip, the guard leaves several unblocked rungs and a second compatible wall can close the current unblocked rung while retaining a bypass.

For k from 1 to 5, enumerate all compatible sets of k attacker walls. A first filter considers gaps 2 through 7. If a strip contains no effective wall, the defender closes the rung. With only one effective vertical wall, the same certificate works on c through g, and extends to b through h if the wall splits only one row. Therefore at least k among the six strips must be capable of avoiding a stop to fit the lateral budget. The filter grants every strip whose placement guarantee could fail under those tests.

Next test each exact wall set one strip at a time. On a strip with no attacker horizontal wall at its gap, a proposed defending wall is sufficient when both deleted edges have replacement paths within the two rows. The test uses every final attacker wall that affects the strip, so any actual subset still permits the same bypasses. Earlier defending walls lie at other gaps. A gap occupied by an attacker horizontal wall is left unclassified. In the top strip, the test also installs each guard that could coexist with the final attacker walls and intersects the resulting stop sets. The e-file is stopped in every case.

The resulting mask at each gap identifies entry files from which a win must first cross that gap on a different file. The dynamic program charges the absolute change in file at each crossing and includes the cost of reaching the entry to row 2 from the e-file. At the last gap a diagonal can finish the game after the pawn successfully enters row 9. The dynamic program models the file of entry to the last rung, so it does not charge the diagonal as a lateral move. This permits additional traces and preserves every real attack.

## Exact check of the remaining wall sets

For each retained set, replay the fixed strategy against every possible pawn move and wall placement of the attacker, in both normalized move orders. A state can be cut when its ordinary goal distance plus its unspent attacker moves from the set exceeds its time budget. A second cut applies if a required wall now conflicts with an installed wall. Both are necessary conditions. The check records no attack arriving within fourteen turns.

| Attacker walls | Compatible sets | Sets retained | Exact states examined |
| --- | ---: | ---: | ---: |
| 1 | 128 | 8 | 29,460 |
| 2 | 7,952 | 712 | 2,461,480 |
| 3 | 319,520 | 608 | 1,620,785 |
| 4 | 9,336,404 | 3,561 | 5,782,979 |
| 5 | 211,491,832 | 19,740 | 17,090,004 |

The exact check expands 26,984,708 states over 49,258 combinations of wall set and move order. The earlier Python legality and pawn implementation separately reproduces the no-win result through k = 4.

~~~powershell
node 'research-root-delay-14.mjs' 1 2 3 4 5
node 'research-root-delay-14-exact.mjs' 1 2 3 4 5
& 'python' -B 'research-root-delay-13-exact.py' 1 2 3 4 --fourteen
~~~

[Candidate enumeration](research-root-delay-14.mjs) · [Exact checker](research-root-delay-14-exact.mjs) · [Exact results](research-root-delay-14-js-12345.json) · [Thirteen-turn proof](research-root-delay-13.md)
