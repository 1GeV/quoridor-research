# Turn-16 opening defense after the edge counterexample

The original opening defense survives the opponent's first fifteen turns in both move orders. Its sixteenth turn can be breached with four walls. The counterexample and its mirror independently replay under the coordinate rules in both move orders. The attacker uses four lateral steps on rank 1, then advances through the outer file with a seam of four vertical walls. The defender's attempted horizontal stops would remove the attacker's last route.

Averroes's patch tests an outer-file stop across the top gap once the attacker has spent three walls and taken at least seven turns. If the wall is legal and the revised ordinary distance exceeds the remaining time to turn 16, the defender places it and shuttles on the guarded back row. The proof preserves the fifteen-turn guarantee. It covers arbitrary pawn moves and wall orders for the two specific mirror-image four-wall sets. The patch's coverage of all outer-file four-wall attacks is under investigation. [Counterexample replay](research-root-delay-16-four-edge-counterexample-check.json) · [Patch proof and scope](parallel-root16-shaft-patch.md)

## Four-wall attacks away from the outer files

For the original defense, the two full enumeration ranges covered **9,336,404** compatible final four-wall layouts. The all-horizontal argument and strip tests leave **166,470** layouts for exact replay, with **97,213,056** total visits in both move orders. No turn-16 win was found for an attacker that stays off the outer files while the game is live.

At most four ordinary lateral steps fit in the horizon. The minimum cost of changing files between consecutive first upward crossings is their absolute file difference. If two consecutive first crossings use the same file, a stop on first arrival permanently closes the latter rung, even if the pawn leaves that file before returning. Treating the rungs of the first gap as unrestricted and using the two-row stop tests for gaps 2 through 8 gives an overapproximation of all possible attacking paths. A turn-16 breach must pass it. This implementation then searches all legal moves and placements for every retained layout, disallowing live squares on either outer file. The reported bound is a computational result. [Scan and replay](research-root-delay-16-four.mjs) · [Batch 0–23](research-root-delay-16-four-0-24-timed-interior.json) · [Batch 24–124](research-root-delay-16-four-24-125-timed-interior.json)

~~~powershell
node research-root-delay-16-four.mjs --first=0:24 --interior --timed-stops --all-crossings
node research-root-delay-16-four.mjs --first=24:125 --interior --timed-stops --all-crossings
~~~

## Five walls with one vertical

With five walls the attacker has at most three ordinary lateral steps. Every possible sequence of first upward rung files lies among the **776** sequences with cumulative variation at most three from file e and a final rung outside file e. The sequences are necessary conditions and capture downward excursions through the same bound, without specifying when a pawn moves or a wall is placed.

For each choice of attacker vertical wall and compatible guard, and for each unchanged file between successive rungs, the local search builds inclusion-minimal horizontal sets that defeat the sufficient strip stop. A wall spanning the required crossing rung can only arrive after the crossing, so it is irrelevant to the first stop attempt. All verticals are included in the local relaxation, regardless of placement time. Earlier successful defender stops occur at other gaps or would already have killed the required crossing. The early special H(d,2) directly closes the required file e at gap 2. Combining the local constraints and filling spare placement slots yields **10** distinct compatible final layouts. The full replay found no win in either move order, with **7,248** search visits. With two verticals, the same method yields **24,272** candidate layouts across **1,960** compatible vertical pairs. All were replayed in both move orders, with **18,235,488** search visits and no win. [Enumerator](research-root-delay-16-orientation-scan.mjs) · [One vertical](research-root-delay-16-five-one-vertical.json) · [Two verticals](research-root-delay-16-five-2-verticals.json)

## Six walls with at most two verticals

At most two lateral steps remain after eight advances and six placements. In the relevant traces the first arrival file is at least two columns from either edge, so the left and right three-column strips used by the seven-wall argument both fit. At a straight gap each side requires an earlier obstruction. No horizontal may hit both sides because it would have to close the crossing rung. Each vertical can supply at most three incidences and the guard can contribute at most one. With six walls and v verticals, the supply is at most 7 + 2v. At least five straight gaps require ten incidences. This excludes zero and one vertical. With two verticals, six straight gaps would need twelve incidences, more than the maximum eleven. The two lateral steps therefore occur at distinct ranks among 2 through 8. They have the same direction because their net displacement is nonzero.

The checker enumerates the **42** direction and lateral-rank choices. It covers both possibly consistent guards and every compatible vertical pair. It assigns a horizontal wall to each uncovered incidence and fills any remaining horizontal slots. The time-aware strip test retains only **1,318** of **42,104** trace-layout pairs. With the fixed pawn traces, **2,636** exact searches in both move orders found no win over **936,780** visits. [Enumerator](research-root-delay-16-six-two-vertical.mjs) · [Replay totals](research-root-delay-16-six-two-vertical.json)

~~~powershell
node --max-old-space-size=160 research-root-delay-16-orientation-scan.mjs --all-crossings
node --max-old-space-size=160 research-root-delay-16-orientation-scan.mjs --verticals=2 --all-crossings
node --max-old-space-size=96 research-root-delay-16-six-two-vertical.mjs --all-crossings
~~~

## Adaptive protection and the remaining orientation cases

The completed three-placement wrapper handles all 58 canonical four-wall breaches along the outer files. It tests the attacker's complete move and wall set after each optional defensive placement, then uses the back-row distance bound to finish the 16-turn defense. Lean checks that any winning run against that shuttling continuation yields an ordinary route on the reference board no longer than the run. A terminal jump is truncated at its entry into the goal row. [Full four-wall census and repair replay](parallel-root16-outer-four.md) · [Lean source](RootShuttleLowerBound.lean) · [Lean log](RootShuttleLowerBound.log)

The grouped strip test also covers five, six and seven placements with exactly three vertical walls. The respective counts retained for replay are 179,550, 12,270 and 450 distinct layouts. Both move orders completed without a winning attack. A direct six-wall two-vertical scan with the grouped strip method independently narrowed its different initial candidate set to 1,313 layouts and agreed with the fixed-trace incidence calculation. The higher vertical counts remain under test.

For seven walls there is exactly one lateral move. On each of its 16 pawn traces, enumerate the placement sets that could have supplied every strip obstruction. A wall which closes a later edge of that very trace cannot have been present at the current strip. The set-cover search branches on the uncovered strip with the fewest available placements, with the compatible top guard fixed. The time-aware two-row route check then reduces exact replay further. [Seven-wall search](research-root-delay-16-seven-incidences.mjs) · [Independent broad three-vertical scan](research-root-delay-16-seven-3-verticals.json)

## Six attacking walls at turn 16

The guarded back-row defense survives the first 16 attacking turns in both move orders when the attacker uses exactly six walls before finishing. The same defense was previously checked through turn 15. With six wall placements, eight advances and at least one lateral move, a win using one lateral move must occur by turn 15. The guard closes the rung in file e, which is the initial file. Lean verifies that a turn-16 finish with six walls requires two lateral moves in the same direction with no retreat. There are 72 corresponding traces.

For the two-lateral traces, the three-column strip argument requires at least ten obstructions. A horizontal placement can provide at most one, a vertical at most three, and the back-row guard at most one. The maximum supply is seven with zero verticals and nine with one. The aggregation verifies these incidence bounds over every trace and guard. It checks coverage of all reported orientation splits with two or more verticals and finds zero attacking wins across 2,122,398 exact replay calls. Individual layouts may recur across traces and move orders.

[Lean move count](RootTurnSixteen.lean) · [Aggregation and numerical incidences](research-root-delay-16-six-complete.mjs) · [Results](research-root-delay-16-six-complete-check.json)

## Seven attacking walls at turn 16

The seven-wall attack has exactly one lateral step. All 16 possible pawn traces, with eight ranks and two directions for the lateral move, are accounted for in both move orders. Two coordinate-replayed attacks reach the goal on turn 16 against the original defense. The attacker crosses from e2 to f2 before the guard is installed and uses timed walls to keep the first-arrival stops illegal.

The repaired defender considers a horizontal wall whenever the guard is installed. If the wall is legal and leaves the attacker farther from the goal than their remaining turn count, the defender places it and shuttles between the endpoints of the guard. The guard crosses the vertical wall that could close this shuttle edge. A later wall cannot shorten the ordinary distance, and a terminal diagonal requires entry to the back row. Lean verifies the route-length bound. In the all-vertical witness Hf2 gives distance 9 with seven turns left. In the six-vertical witness Hf7 gives distance 5 with four turns left.

For a fixed trace and an unshifted first arrival, test a proposed stop on a layout containing every wall that could precede the crossing. Every actual attacker wall on that turn belongs to the final set and leaves the required suffix open. Earlier defender stops occur only at ranks with lateral moves and leave the exit rung open. Taking their union and including the guard bounds the actual layout. If both routes survive after adding the proposed stop even on the larger layout, the canonical defender will close the required rung. The Lean proof covers the layout inclusion and legality argument. The search checks finite trace coverage and replays the wall orders that survive this test.

The aggregate accounts for all eight orientation splits. It checks 2,255,030 exact calls, along with 4,864 spot checks of ruled-out cases and three replays using the adaptive repair. Proofs for orientations or traces that already survive the original defense transfer to the repaired policy because each added switch certifies the remaining horizon. The five-wall multi-rank cases with four or five verticals remain a separate obligation.

[Lean wall legality](WallBatchSchedule.lean) · [Lean distance bound](RootShuttleLowerBound.lean) · [Aggregation](research-root-delay-16-seven-complete.mjs) · [Coverage](research-root-delay-16-seven-complete-check.json)

