# Fifteen-turn defense from the standard opening

The defense starts with the back-row guard and the first stop attempts from the fourteen-turn proof. It also tries up to two extra horizontal placements when the attacker changes square and returns to or stays on its highest live rank. A placed wall spends one extra attempt. The whole policy uses at most ten walls. The seven first-stop guarantees still apply since an extra placement at an earlier rank does not cut or conflict within the strip of any later rank.

With k attacker walls, a fifteen-turn win requires eight advances and has at most 7−k turns left for sideways movement or lost progress. At eight or more walls a win is impossible by turn count. At seven walls the straight e-file route is cut by the guard.

The exact check covered all 2,159,634 wall sets retained by the reductions, in both normalized move orders. The totals include 1,528,794,670 visits to search nodes, including pruned and repeated visits. No attacker arrives on the goal row in the first fifteen turns. A forced win therefore takes at least 31 half-turns for the first player and 32 for the second in the worst case. The standard opening outcome remains open.

## Six-wall corridor reduction

With six walls, the attacker has exactly one surplus turn beyond the eight necessary advances. It has to move off file e because the guard closes e8–e9. The pawn path therefore consists of eight ordinary rank advances, including an ordinary rung entry for the final diagonal if used, and exactly one lateral step from e to d or f. The row of that lateral step determines sixteen possible traces.

At a lower gap not used for the lateral step, a compatible wall must be able to obstruct each of two three-column strips near the attacking file. In the left triple, the candidate defending wall closes the two rightmost rungs. In the right triple, it closes the two leftmost rungs. If either triple is unaffected by attacker walls, the third rung and two intact horizontal paths bypass the deletion. The wall is legal by preservation of both goal routes. Earlier defending placements are at other gaps. An unaffected triple would then force an extra lateral step. This proves that every winning final wall set intersects both local collections for every visited lower gap, except at the sole lateral step.

A constrained enumeration solves those intersections, tests compatibility and confirms the resulting file traces against the seven stop masks. It retains 361,868 distinct sets across the sixteen traces. The unfiltered six-wall enumeration hit the deliberately limited 768 MiB Node heap. The corridor enumeration completed within that heap. The exhaustive replay of the retained sets uses the independent full wall and pawn rules.

[Lean strip bypass and move count](WallStripBypasses.lean) · [Corridor enumerator](research-root-delay-15-six-corridors.mjs) · [Zero-through-three-wall results](research-root-delay-15-js-0123.json) · [Exact checker](research-root-delay-14-exact.mjs)

## Reproduction

Run each command from this directory. The ranged five-wall searches have disjoint outputs. The aggregation checks that they cover every candidate index, including the last batch of 830 cases.

~~~powershell
node research-root-delay-14.mjs --fifteen 1 2 3 4 5
node research-root-delay-15-six-corridors.mjs
node research-root-delay-14-exact.mjs --fifteen 0 1 2 3
node research-root-delay-14-exact.mjs --fifteen 4
foreach ($start in 0..14) {
    node research-root-delay-14-exact.mjs --fifteen 5 --all-crossings "--start=$($start*100000)" --count=100000
}
node research-root-delay-14-exact.mjs --fifteen 6 --corridor-six --all-crossings
node research-root-delay-15-aggregate.mjs
~~~

The crossing-count prune tracks the first upward crossing of each rank gap in the rest of the game. Those crossings must use rungs still open in the current position. The sum of their changes in file is a lower bound on the lateral steps. At future ranks the strip test can also rule out crossing on the file used at first arrival on that rank. The strategy always retains a back-row escape for B. Lean checks that an attacker following a shortest legal route eventually beats that restricted strategy even if more walls are placed along the way. The termination proof accompanies the finite lower bound.

[Coverage and totals](research-root-delay-15-results.json) · [Aggregation](research-root-delay-15-aggregate.mjs) · [Back-row termination](back-row-shuttle.md)
