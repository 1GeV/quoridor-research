# Continuation checkpoint

## Objective and execution constraints

Determine the perfect-play outcome of the fixed standard two-player 9×9 opening, with A at e1 going first toward row 9 and B at e9 aiming for row 1. Both have ten walls. Walls follow the usual non-crossing and non-overlap rules and must preserve both static routes. The opponent pawn is ignored for wall legality. Straight jumps take precedence over diagonal jumps. Goal arrival ends the game. An infinite play gives neither player a win.

All writes belong in ../ongoing. Use low CPU and bounded checks. Use python for Python. Lean 4.32.0 and the existing Mathlib build work. The Lean executable is lean. Set LEAN_PATH to the package .lake/build/lib/lean paths under .lake/packages.

## Continuation update

The Vc8 g4 frontier after A:c7 on half-turn 57 is fully covered. A wins by
half-turn 83 against all 79 legal B replies on half-turn 58. Seven groups
cover 72 wall replies with a shared live-wall policy. Full-rule certificates
cover three wall exceptions and four pawn replies. The independently replayed
live-wall decisions occupy 1,752 shared rows instead of 16,653 separate
rows. A useful next frontier is B's response to c6 on half-turn 55.
[Complete proof and reproduction](vc8-g4-complete.md) ·
[Coverage and prefix](vc8-g4-verified.json)

The Vc8 g4 pilot proves a uniform A pawn policy while B still has one wall across six previously open first-wall replies that preserve c7–c8. The exact replay checks 46,921 transitions and certifies A wins by half-turn 83. The previously solved Hb7 and Hc7 cuts share a second uniform policy at the same g4 arrival. Both policies may switch to a layout-specific tail after the last B wall. [Shared live-wall pilot](vc8-one-wall-shared-policy.md) · [Six-layout replay](vc8-one-wall-shared-policy-g4-preserve-check.json)

The Vc8 Stage 256 Ha1 last-wall policy tail independently replays on 202 of 208 legal immediate last-wall replies from three near-contact pawn positions. Ha8 and Hb8 each cover three of the remaining replies. The three verified templates cover the 70 actual last-wall layouts and preserve the half-turn-83 deadline. The stored template rows for this cohort shrink from 30,511 to 1,471. At the earlier c7 frontier, the Hc7 policy and the shared-tail variant both pass the three Hc7 controls and zero of 225 alternate half-turn-58 starts. This reduces proof duplication within the solved Hc7 branch. The earlier wall alternatives remain open. [Scope and replay](vc8-ranked-policy-transport.md) · [Output](vc8-ranked-policy-transport.json)

On 2026-11-27 the local watcher completed its verification of the eight-attacking-wall scan. All nine splits by wall orientation passed, with 16 certified traces per split and no unresolved witness. The aggregate checker also replayed all 101 legal replies for the all-vertical repair. This covers exactly eight attacking walls and finishes by the attacker's 17th turn. The other wall counts are still needed for the full turn-17 bound. [Local verdict](research-root-delay-17-local-summary.md) · [Aggregate checker](research-root-delay-17-eight-coverage.py) · [Coverage report](research-root-delay-17-eight-coverage-check.json)

Both move orders are covered by the completed scan. In the all-vertical split, nine traces passed with the one-wall switch before the independent repair of its witness. Seven further traces passed with the two-wall switch. Lean verifies how a legal preparation against every reply composes with the corresponding second defensive action and a certified tail. [Lean lemma](RootCertifiedSwitch.lean) · [Final all-vertical replay](research-root-delay-17-eight-incidences-8-9-16-suffix-global-stop-audit-distance-repair-two-walls.json)

The exact predecessor replay now covers 104 of 106 B replies after A's d8 move on half-turn 33. Both western residuals win after A plays Vc7. B's Va6 in the Va8 branch takes Vc5, with 84 of 84 replies covered. The composed bounds after Hb8, Va7 and Va8 are 95, 27 and 89 half-turns. Only immediate Vc7 and Vc8 remain open at this parent. The standard opening is open. [Proof and reproduction](frontier-roof-western-transpositions.md) · [Composition checker](frontier-roof-western-compose.py) · [Result](frontier-roof-western-composed-check.json)

Lean classifies seven attacking walls through turn 17. A possible finish takes either one lateral step by turn 16 or two in the same direction at turn 17, with no retreat. The scans for zero through three vertical walls now each cover all 16 one-lateral and 72 two-lateral traces, with no witness found. The three-vertical two-lateral split is covered by the first 14 traces and the 14:72 continuation. The next seven-wall splits are four through seven verticals. For six attacking walls, the remaining turn-17 move counts are one retreat and one lateral or three laterals without a retreat. The full turn-17 defense remains open. [Lean log](RootTurnSixteen.log) · [Three-vertical prefix](research-root-delay-17-seven-incidences-3-suffix-global-stop-audit-distance-repair-two-walls.json) · [Continuation](research-root-delay-17-seven-incidences-3-14-72-suffix-global-stop-audit-distance-repair-two-walls.json)

For the d8 parent, the Hb8, Va7 and Va8 branches now have a shared two-position obligation. A plays c8 and has checked answers for 101/103, 101/102 and 102/103 B replies, respectively. The other four histories match in pairs at c8/h4 with A to move and reserves (5,5). Exact equality of both pawns, turn, wall stocks and the layout also transfers the Vb7 certificate after Hb8, c8, Vb7, with a 93-half-turn bound. [Derivation](frontier-roof-western-transpositions.md) · [Replay report](frontier-roof-open-entries-check.json)

The late Vb7 branch is fully certified. A wins within 95 half-turns after Vb7. After c8, Hb8, Vc7 the replay covers all 92 legal B replies. For the predecessor after d8 on half-turn 33, exact history and state replay compose this branch with Stages 80 and 82. A now has certified wins after 101 of 106 B replies. The five remaining rows in this composition are Hb8, Va7, Va8, Vc7, and Vc8. The standard opening remains unresolved. [First replies](frontier-vb7-c8-first-reply-census-check.json) · [Predecessor verifier](frontier-roof-predecessor-compose.py) · [Predecessor report](frontier-roof-predecessor-composed-check.json)

The 64-round Gen85 EMA run completed 512 self-play games and 1,024 optimizer updates. The first independent replay of the held-out cohort found six wins, nine losses, and one unfinished game at the 240-half-turn limit against the published Claustrophobia reference. Both sides used the 1,200 ms move budget including inference. This result leaves the candidate below the release gate. Training and match report (local experiment)

Lean proves a uniform 215,082-half-turn deadline for any forced win from the standard opening. It compresses the winning rank within each fixed-wall phase, then budgets one phase per wall placement plus the initial phase. An arithmetic injective encoding proves the bound of 10,242 live pawn-and-turn positions per phase. The proof uses neither an enumerated full arena nor native evaluation. [Lean](PhaseHorizon.lean) · [Verification log](PhaseHorizon.log)

The all-vertical scan found a rightward rank-2 counterexample against a single-wall distance switch and replayed it independently. The defender can instead use Hb2 on turn 7, then a checked choice after each of 101 attacker replies. The two-wall wrapper covers every legal reply before choosing a second wall or shuttling. It eliminated six canonical attacks that survived the single-wall repair on the rightward rank-2 trace. [Coordinate replay](research-root-delay-17-eight-incidences-8-suffix-global-stop-audit-distance-repair-any-horizontal-coordinate-check.json) · [Two-wall certificate](research-root-delay-17-two-wall-check.json)

The completed native replay settles all 92 B replies at the reference c7/g4 arrival. A wins within 90 half-turns from that arrival. If B chooses Vb5, A places Vc5 and then wins with pawn moves while all four B walls remain available. The checker traverses 250,328,598 states and 1,005,725,166 transitions. All 86 valid g4/wall transpositions now transfer checked policies. The c7 census is 8,000 of 8,132 and the c8 census is 29 of 92. Session 26991 independently replays a completed 3.43 GB family certificate for 77 seeds. On completion, run the c7 wall–pawn composition, c7 pair census, and c8 first-reply census again before making any broader claim. The second checker for the reference composition remains in session 26321. [Reference composition](frontier-vb7-c7-early-vb5-complete-check.json) · [Transpositions](frontier-vb7-c7-wall-pawn-transpositions-check.json)

Lean checks the turn-17 high-stock move count. If a winning guarded trace uses at least eight attacking walls by turn 17, it uses exactly eight, advances eight ranks without retreat, and makes exactly one lateral move. The completed eight-wall scan tests those traces. Extending the defense to all turn-17 wall counts and determining the standard opening outcome remain open. [Lean count](RootTurnSixteen.lean)

The standard opening has a verified 16-turn defense in either move order. The 896 remaining five-wall pawn traces are now exhausted in each of the four-vertical and five-vertical splits. The composed defense follows the timed back-row policy until either the three-placement repair or a horizontal distance exit certifies the remaining horizon. Any forced win requires at least 33 half-turns for the first player or 34 for the second. The perfect-play outcome is still unresolved. [Proof and scope](research-root-delay-16.md) · [Coverage](research-root-delay-16-complete-check.json)

The whole-board test for a fixed pawn trace verifies an otherwise legal defensive stop on a superset of every possible current layout. It includes attacker placements only when they preserve the remaining trace edges and includes compatible earlier defender stops that leave each lateral rank's exit open. Lean verifies the wall-legality transfer under these assumptions. On the seven-wall five-vertical rightward rank-2 trace, the test reduced the full replay count from 600,198 to 30 and cross-checked 256 of the skipped cases. On the six-wall five-vertical sample with laterals at ranks 1 and 6 it also cross-checked all 170 skipped replays. [Lean](WallBatchSchedule.lean) · [Seven-wall comparison](research-root-delay-16-seven-incidences-5-9-10-global-stop-audit.json) · [Six-wall comparison](research-root-delay-16-six-incidences-5-5-6-suffix-global-stop-audit.json)

Two seven-wall turn-16 counterexamples beat the canonical defense. For the all-vertical line, Hf2 on attacker turn 9 leaves distance 9 with 7 turns remaining. In the six-vertical line Hf7 on turn 12 leaves distance 5 with 4 turns remaining. A single repair checks all horizontal slots on each guarded turn and switches to shuttling when a legal placement pushes the distance beyond the clock. The revised policy covers every orientation split for exactly seven attacking walls in both move orders. The aggregation covers 2,255,030 exact replays, apart from 4,864 spot checks of excluded layouts and three extra adaptive replays. The restricted current-rank repair used for the all-vertical scan is subsumed because each broader switch independently proves survival through the horizon. [Seven-wall aggregate](research-root-delay-16-seven-complete-check.json) · [All-vertical witness](research-root-delay-16-seven-incidences-7-suffix-global-stop-audit-coordinate-check.json) · [Six-vertical witness](research-root-delay-16-seven-incidences-6-9-16-suffix-global-stop-audit-distance-repair-coordinate-check.json)

In the late Vb7 branch, an independent C# replay certified A's Vc5 reply to the Va6/Va8 pair in either order. It verifies 7,496,483 states in 87,409 layouts and a finish within 67 half-turns after Vc5, with all three remaining B walls available. The fixed-c7 census stands at 7,998 of 8,132 verified pairs and the adaptive first-reply census at 28 of 92. Every currently unresolved c7 pair contains Vb5. The two ongoing streamed replays are expected to leave four such pairs, already bypassed by earlier c8 repairs. The planned transfers are coverage predictions until the replay checks finish. [Checked pair](slice-c7-va6-va8-prep-Vc5.json.proof-summary-native-verification.json) · [Census](frontier-vb7-c7-pair-census.json) · [First replies](frontier-vb7-c8-first-reply-census-check.json)

The six-wall turn-16 analysis is complete for all seven orientation splits. The turn-15 bound discharges paths with one lateral step. The two-lateral aggregation validates 2,122,398 exact replay calls across two through six verticals and checks the separate incidence bounds for zero and one vertical. Seven-wall splits with five through seven verticals remain in session 53035. [Six-wall aggregate](research-root-delay-16-six-complete-check.json)

The general protected-suffix theorem now passes Lean. A legal wall cannot cut a remaining route edge if adding it to the reference board destroys either required static path. The pawn projection overestimates both jump choices and wall-induced stays, and the rank bound decreases at every actual move. A single Hb5 table then certifies **2,907 of 3,711** two-wall positions in the Vb7 continuation. The census after the shared proof and the broad replay is **7,316 of 8,132** verified two-reply histories. The outstanding pairs concentrate around Vb5, Hc5, Va6, Va8, Vc3 and Vc4. Ptolemy works on the Vc3 and Vc4 transfer. Session 92255 checks the direct remainder other than Vb5. Session 71988 classifies 77 Vb5 pairs from the exact legal state after A plays Vc5 in each pair. It has no independent outcome certificate yet. [Lean](ProtectedPawnSuffix.lean) · [Shared Hb5 replay](vb7-hb5-frontier-result.json) · [Vb5 family seed builder](slice-c7-vb5-h4-queries.py)


Lean verified when two opponent walls can be swapped around an ordinary pawn step. The assumptions include an open step in the final layout, endpoint goal routes, and compatibility of the two walls. A more general Lean theorem permits a wall to cut a segment edge after the pawn has crossed it. For an ordinary pawn sequence with a stationary opponent who places walls, the wall order must respect the last use of each deleted edge. Once these constraints hold, validating the final layout's two goal routes suffices to validate earlier wall placements. [Two-wall Lean proof](WallOrderTransposition.lean) · [Schedule Lean proof](WallBatchSchedule.lean)

For the fixed c8–c7–c6 descent and three B wall placements, the scheduling count agreed with every explicit replay. It reduces **613,650** legal wall histories to **107,109** exact positions. There are 99,858 layouts admitting all six orders and 7,251 admitting two. In the latter a wall through c7–c6, Hb6 or Hc6, must be last. This counts reachable positions for a fixed A policy. It does not prove a win from them. [Replay](frontier-vb7-three-wall-schedule-check.json) · [Reproduction](frontier-vb7-three-wall-schedule.py)

The two-reply Vb7 census reached **2,170 of 8,132** fully verified sequences, with every second reply covered for **12 of 92** first choices. The one remaining mixed position is g4 and Vb5 in either order. The separate streamed certificate is still running in session 26321. The adaptive c7 wall screen runs in session 15453 for the first four batches of 96; it preserves exact-state transpositions and replays the selected proof in a separate pass. [Census](frontier-vb7-c7-pair-census.json) · [Adaptive batch runner](frontier-vb7-c7-two-wall-adaptive-batch.py)


The reference `g4, c7` still has one open replay obligation. Exact classification found that `Vc5` after `Vb5` wins with pawn moves only while B retains four walls. Session 26321 finished classification and is emitting the ranked policy before independent Python replay. Its progress JSON describes classification only. Wait for the proof-summary verification file before composing the reference. Run `frontier-vb7-c7-early-vb5-complete-verify.py`, `frontier-vb7-c7-wall-pawn-transpositions.py`, and `frontier-vb7-c7-pair-census.py` afterward.

Lean verified the turn count with the defense on its back row. Count a terminal diagonal by its first vertical edge. The guard blocks e8–e9, so that rung cannot be in file e. With at least six attacker walls and a finish by turn 16, every advance increases the row, there is no retreat, and at least one move goes sideways. If there is one lateral move and six walls, the finish must occur by turn 15 under the same defense. The existing turn-15 six-wall replay checked all 361,868 retained layouts in both orders. This discharges the six-wall one-lateral family. Six-wall breakthroughs newly relevant to turn 16 must take two lateral steps in the same direction, the 72 traces under test. Eight wall placements leave too few turns. [Lean proof](RootTurnSixteen.lean) · [Lean log](RootTurnSixteen.log) · [Turn-15 replay](research-root-delay-15-js-6-crossings-corridor.json)

The optional fixed-trace suffix check rejects a state as soon as a wall already on the board blocks an edge needed on the remaining trace. It also removes walls cutting the final rung from candidate final layouts. The four verified positive edge counterexamples and 12 negative fixtures agreed with the previous exact checker. Replaying trace index 5 of the six-wall five-vertical scan kept the same 170 exact calls and reduced visits from 89,514 to 84,466. The running scans retain their original options and output paths. [Regression](research-root-fixed-trace-suffix.test.mjs) · [Suffix trace result](research-root-delay-16-six-incidences-5-5-6-suffix.json)

For the late Vb7 branch after Vc7, two B wall replies have 7,422 legal histories and 3,711 exact positions. Both orders give the same state for every position. The first screen and replay certify 570 positions, covering 1,140 histories. The early-preparation repair certifies eight more positions, clearing the remaining two-wall gaps for the first replies Hb4, Va5, Va7, Vb3, and Vb4. Mixed wall and pawn replies yield 696 histories and 352 exact positions. The projected-route screen certifies 28 of those positions. The six exceptional Vg3 and Vg4 wall-first pawn replies to h3, h5, and i4 all admit wins within 23 half-turns from the next A turn. The h5 sample closes Hb5/Va8. Hc4 and Hc5 followed by Vb5 at c6 remain open under that sample's policy. [Two-wall replay](frontier-vb7-c7-two-wall-0-3711-projected-check.json) · [Early-preparation replay](frontier-vb7-c7-two-wall-near-closure-check.json) · [Pair census](frontier-vb7-c7-pair-census.json)

## Latest continuation (2026-11-27)

The reference c6/f4 continuation is independently verified over **201,188,826 states**, **1,877,621 layouts**, and **809,241,241 transitions**. The c4 proof covers all 3,306 required continuations. Together with the 93 short-route assignments it settles all 94 replies at the reference c6/f4 arrival within 81 more half-turns. The parent at `g4, c7` now has checked A wins against **91 of 92** immediate B replies within 84 half-turns. The composition checks exact-state transpositions, 137 uses of the shared c4 strategy, and five earlier route preparations. The only open parent reply is immediate `Vb5`. Playing `Vc5` while still on c7 transfers to c4 under all legal replies. The transfer yields 84,176 c4 states, of which 3,306 match the verified family and 80,870 are additional. Session 49407 is classifying the additional states under the pawn-only A restriction. [Complete c6 reference replay](frontier-vb7-c6-contact-complete-check.json) · [Parent composition](frontier-vb7-c7-g4-parent-check.json) · [Early Vb5 transfer](frontier-vb7-c7-early-vb5-transfer-check.json)

The early `Vb5` calculation has finished. It classifies all 80,870 additional c4 arrivals as pawn-only A wins and also classifies the c7 entry immediately after `Vc5` as an A win. Session 26321 is generating a strategy directly from this single c7 entry and then replaying it independently. After replay, run `frontier-vb7-c7-early-vb5-complete-verify.py` to compose all 92 replies to the reference c7 arrival. [Exact classification](slice-c4-early-vb5-a-only.json.queries.json) · [Composition script](frontier-vb7-c7-early-vb5-complete-verify.py)

The seven-wall fixed-trace incidence scan completed the four-vertical split. It checked 682,240 layout-and-move-order cases and found zero breakthroughs. The five-through-seven-vertical scans run in sequence in session 53035. Independent coordinate replay verifies the guard preference filter on all 246 compatible early layouts. The six-wall four-vertical split also finished, exhausting 296,820 retained layouts in both move orders with no breakthrough. Six-wall splits with five and six verticals are under test in session 32992. [Seven-wall four-vertical results](research-root-delay-16-seven-incidences-4.json) · [Six-wall four-vertical results](research-root-delay-16-six-4-verticals.json)

All 14 histories in which B chooses two pawn moves during the transfer to c6 now have independently checked wins for A. They occupy seven exact positions. Moving the wall first and the pawn to g4 second lets 85 further histories reuse the c7 proofs. Vb5 is pending and Vg3/Vg4 make the g4 pawn move illegal. The next h5 wall sample is running in session 43900. [Pawn histories](frontier-vb7-c6-two-pawn-family-check.json) · [Wall–pawn transpositions](frontier-vb7-c7-wall-pawn-transpositions-check.json)

The adaptive back-row wrapper now excludes every attacker win by turn 16 with at most four attacking walls in both move orders. The original defender admits 58 outer-file counterexamples across 30 four-wall layouts. The new wrapper verifies adaptive policies using up to three placements and discharges all 58 while covering every legal attacker reply after it switches. Lean checks the shortest-route lower bound used for the shuttling continuations. Five through seven attacking walls remain open in general. The canonical defender also survives all tested cases with five walls and up to three verticals, six walls and up to three verticals, and seven walls and up to three verticals. [Outer-file coverage and replay](parallel-root16-outer-four.md) · [Lean safety proof](RootShuttleLowerBound.lean)

The whole-wall version of the protected-route cutoff proved a finish on 77 of 454 eligible turns in 36 archived local Expert test games. The independent checker enumerated both orientations of every possible wall that cuts each protected edge. Five proposed moves from the earlier bridge-only cutoff differed from the historical game, and four from the whole-wall cutoff differed. All these differences occur outside losses and unfinished games. The direct-only whole-wall version measured 0.13 ms p95 locally, and the version trying setup walls measured 3.52 ms p95. The archive supplies no evidence of recovering a loss. [Whole-wall audit](frontier-goal-bridge-expert-audit-full-cut.json)

The turn-16 four-wall scan enumerated **9,336,404** compatible final attacker layouts. The all-horizontal theorem and the two-row strip tests left **1,425,857** layouts for exact replay in both move orders. The first anchor replay covered 32,490 retained layouts. The next batch found a winning edge attack with `V(a,1), V(a,3), V(a,5), V(a,7)`. Its coordinate replay confirms the attack and its mirror in both move orders. The original defense therefore fails by turn 16 and the turn-15 bounds still hold. [Four-wall scan](research-root-delay-16-four.mjs) · [Verified counterexample](research-root-delay-16-four-edge-counterexample-check.json)

The off-boundary replay now covers all four-wall layouts. It found no interior breakthrough over 166,470 retained layouts and 97,213,056 visits. Averroes's legal top-wall patch blocks the counterexample family in both move orders while preserving the 15-turn result. Coverage of every outer-file four-wall attack remains a separate task. For five walls, the one- and two-vertical scans retain 10 and 24,272 candidate layouts, with no winning attack. For six walls, counting excludes zero or one vertical, while exact replay excludes the two-vertical cases. Averroes additionally excluded zero, one and two verticals with seven total walls. Lean checks the sampled variation bound, the permanence of a stopped rung, and the existence of inclusion-minimal obstructions. [Reductions, proof scope and reproduction](research-root-delay-16-edge-and-interior.md) · [Seven-wall cases](parallel-root16-two-verticals.md) · [Lean log](RootCrossingVariation.log)

The independent full-rule replay of the c4/b4 strategy succeeded across **27,261,120 states** and **97,508,233 transitions**. A needs no walls and wins within 69 half-turns from that position against B's four remaining walls. At the actual c4/d4 predecessor with stocks (3,4), the combined strategy covers all **84** legal first replies and wins within 70 half-turns. This settles the explicit contact history. The larger c4 family replay is still a separate obligation. [Composed verification](frontier-vb7-c4-contact-complete-check.json)

At the `g4, c7` predecessor there are 92 possible c6 arrivals. The partial composition replay checked 22 arrivals and verified 11 transpositions by exactly matching both pawn squares, side, both stocks and wall layout. It closed six arrivals before the new repairs. The additional both-route repair independently closes `H(b,5), c6, V(a,8)` and thus a seventh arrival. Thirteen further repairs in that partial scan can be composed when the shared c4 proof passes verification. Two `V(b,5)` gaps in that sample still need separate repairs. The completed wall scan feeds the full transposition replay and repair scan in session 33769. [Exact state transpositions](frontier-vb7-c6-g4-transpositions-partial-check.json) · [Repairs and pending branches](frontier-vb7-c6-g4-repairs-partial-check.json)

The independent certificate checker can now check both goal components with integer board masks. The original coordinate implementation agreed on 7,200 component comparisons and all outputs from four complete strategy replays, including 462,604 checked states in the early V(a,8) mixed-stock fixture. An explicit regression covers a disconnected board on which every square can reach the upper row and some cannot reach the lower row. The c6 family composition uses the faster option. The c4/b4 replay was already running with the coordinate checker. [Checker regression](slice-test-bit-route-components.py)

In the two remaining sampled c6 gaps `H(c,4), c6, V(b,5)` and `H(c,5), c6, V(b,5)`, the exact (0,3) computation excludes a pawn-only A win. Each real entry has stocks (4,3). The (1,3) computations are running sequentially in session 77767. The packed solver now tests mixed stocks, using either a winning A exit or a nonwinning B exit as a one-bit flag. A regression caught a binomial-table range error for mixed stocks. After fixing it, the (2,2) early Va8 replay calculation matched all predecessor aggregate counts: 4,288 A wins and 4,802 remaining outcomes. [First (0,3) computation](slice-c6-hc4-vb5-a-only-3.json) · [Packed (2,2) parity](slice-early-va8-two-a-walls-a-only-parity.json)

## Latest solver audit (2026-11-27)

The compact bottom-up evaluator classified all 3,306 actual c4 arrivals in the reference V(b,5) reply family as A wins without using A's remaining walls. The joint strategy has been written with **201,188,826 states** across **1,877,621 layouts**. The composition checker in session 66063 independently reconstructs all 6,603 transfer histories, checks the descendants, then checks the other 93 immediate B replies from c6/f4. That would close the reference c6/f4 position and one of the 4,070 earlier arrivals. Check the final `frontier-vb7-c6-contact-complete-check.json` before treating the branch as verified. [Family certificate summary](slice-c4-family-certificate.json.proof-summary.json) · [Composition verifier](frontier-vb7-c6-contact-complete-verify.py)

At b7/b5 when the earlier H(a,1) is replaced with V(a,8), the same H(a,5) would seal A away from row 9 and is illegal. The (1,2) exact computations agree on B wins and agree on every root-layer aggregate count. At (2,2) the bottom-up computation reports an A win, hence a potential strategy at the actual (3,2). The second run generates a mixed-stock certificate and replays it. [First result](slice-early-va8-two-a-walls.json) · [Geometric H(a,5) condition](parallel-ha5-transfer.md)

The existing opening defense survived sixteen attacker turns for every geometrically compatible set of up to three attacker walls in both move orders. Bounded samples with six and seven walls also found no winning attack. Averroes proves absence of an all-horizontal winning attack with four through seven walls and constrains the unique vertical wall in the seven-wall case. Mixed orientations remain open. [Exact small-stock cases and corridor probes](research-root-delay-16-partial.md) · [Orientation proof](parallel-root16-orientation.md)

The decreasing-stock slice computation now returns A win at c4/b4 with A to move and stocks (0,4), after 1,873,514 four-addition layouts. That strategy would also cover actual stocks (3,4) without using A walls. The exported certificate requires an independent full replay. The `slice-c4-bottom-up-4-certificate.json` process generates it and then runs the composition verifier for the 84-reply c4/d4 predecessor. Check `slice-c4-bottom-up-4-certificate.json.progress.json` and the final `frontier-vb7-c4-contact-complete-check.json`. The certificate uses temporary disk partitions for last-wall seed sets. [Slice result](slice-c4-bottom-up-4-compact.json) · [Composition verifier](frontier-vb7-c4-contact-complete-verify.py)

The new fixed-layout evaluator generates pawn predecessors without an explicit transition graph. Lean checks ordinary, straight-jump and diagonal predecessor equivalence, and 404 layout and exit-mask regression comparisons match the explicit evaluator. Both evaluators reproduce every aggregate label in the independently checked (0,3) slice. A query set of 3,306 exact c4 arrivals uses the same base geometry and can be classified in a single run using `--queries=slice-c4-family-queries.json`. [Lean predecessor proof](slice-reverse-pawn.lean) · [Family queries](slice-c4-family-queries.json)

The full-rule B win after Va8, with actual stocks (3,0), passed independent replay across 590,506 states. The earlier Ha5 repair already works at b7/b5 just after Va6 with stocks (3,2). The check for the seven-half-turn A win there covers 31,865 transitions. Lean checks the abstract transfer of ranks under a changed board and up to three recalculated plies before a reused suffix. The original (3,4) c4/b4 position remains open. [Trap, repairs and reproduction](frontier-vb7-fourth-wall-trap.md).

The c4/b4 three-wall policy reaches a real fourth-wall trap. In the prefix obtained by appending `b5, Ha1, b6, b5, b7, Va6, b6, Vc1, b7, a5, b8, Va8`, the pawns are b8/a5 with A to move and actual stocks (3,0). If A plays pawn-only from there, B forces a win within 12 half-turns. Independent replay checks 40 states and 59 transitions with both remaining stocks set to zero. The capped search at (3,0) did not decide the outcome. The first 1,100 scanned third-wall layouts found 14 such losing exits, all involving Va8. The compression checks rank-decreasing pawn continuations in every wall layout with parallel bit masks and falls back to exact fixed-board analysis. [Probe](slice-c4-fourth-wall-probe-rank-transfer-1100.json) · [Independent replay](frontier-vb7-c4-fourth-wall-zero-win-check.json).

The frontier solver now clears pawn-only proof metadata when a full-rule witness takes its place. Certificate extraction handles a shorter witness found after a shared state was visited and emits only final reachable states. The independent checker accepted the three c4/b7 reduced-stock fixtures and all six outcomes in the 12-case frontier suite. [Reduced-stock replay](frontier-vb7-endgame-lift-fixed-25-check.json) · [Suite replay](frontier-endgame-lift-fixed-suite-check.json).

One move before the Va8 trap, A at b7 against B at a5 with stocks (3,1) can play Ha5. A then forces a win within seven half-turns. Independent replay checks 677 states, 1,342 transitions and all 442 wall replies. This repairs the exact history. [Certificate replay](frontier-vb7-c4-fourth-wall-predecessor-check.json)

From the standard opening either player can hold against the opponent's first fifteen turns with at most ten defending walls. The candidate reductions and exact replay cover 2,159,634 attacking wall sets in each move order, with 1,528,794,670 total search visits. The resulting worst-case lower bounds are 31 half-turns for A and 32 for B. Averroes audited the source, pruning and batch records. A full second implementation of the 15-turn enumeration remains a separate verification task. Lean also verifies a shortest-route progress argument against a defender that stays on the goal row. [Opening proof and reproduction](research-root-delay-15.md) · [Independent audit](research-root-astra-delay-15-audit.md) · [Back-row proof](back-row-shuttle.md)

Either side can defend the standard opening against the opponent's first 14 turns with at most eight walls. The proof enumerates compatible attacker wall sets, checks a two-row relaxation and replays the 24,629 retained sets in both move orders. A forced win, if present, has a worst-case lower bound of 29 half-turns for A and 30 for B. [Full proof and results](research-root-delay-14.md)

From the standard root, a single seven-wall defense holds through the attacking player's first 13 turns. The two-row relaxation leaves 1,375 attacker wall sets. Exact replay excludes each in both move orders over 1,239,688 states. The worst-case lower bounds are now 27 half-turns for an A win and 28 for a B win. [Proof and replay](research-root-delay-13.md)

At the exact c4/b4 contact after B's jump, a pawn-only A strategy wins with stocks (0,3). Independent streaming replay verifies 2,412,428 states and 7,402,527 transitions. The fourth B wall is still in scope for the actual stocks (3,4). [Proof and replay](slice-one-wall-bounds.md#three-defender-walls-after-the-jump-to-b4)

Lean now checks composition through verified win and safety exits of a fixed-layout slice. An outcome sandwich with one remaining wall classified some reduced-stock roots before evaluating every wall layout, but the c6 and c4 A wins against a remaining B wall required all layouts in this ordering. The actual c4/d4 contact position has a checked A policy over 83 of 84 B replies in 16 half-turns, using 12,240 route leaves. The single open reply is B:b4. Expanding the route projection to screen cuts with both players' route legality did not close it. [Slice experiment](slice-one-wall-bounds.md) · [Contact certificate](frontier-vb7-c4-contact-certificate.json)

Lean verifies unique-exit protection and monotonicity under a stronger wall-stock assignment with identical pieces, layout and turn. The V(b,5) response V(c,5) protects the transfer from c6 to c4 through 6,603 B reply pairs. Of the 3,306 c4 arrivals, 316 have a single checked fixed route. Two exact c4 samples have complete adaptive finishes. The c4 family, including the contact at d4, remains open. [Lean results and cut witnesses](wall-route-and-stock.md) · [Continuation results](frontier-vb7-c6-guarded-routes.md#follow-up-after-the-vb5-reply)

The Stage 84 V(b,7) branch has a checked c8 threat and a forced transfer to c6 after the sole delaying reply H(b,8). Full-rule replay groups 8,132 B reply pairs into 4,070 c6 states. At one reference c6 arrival, guarded routes and contact-aware repairs cover 93/94 B replies through half-turn 20 measured from that position. The remaining reply is V(b,5). [Funnel](frontier-vb7-c8-funnel.md) · [Guarded continuation](frontier-vb7-c6-guarded-routes.md)

On the Stage 84 V(b,7) branch, a checked B policy excludes A wins through 19 half-turns starting at d8/h4 with reserves (5,6). It covers all 101 legal initial A moves. The independent replay checks 112,889 ranked states and 471,176 grouped attacker wall actions. [Proof and replay](frontier-vb7-tempo.md)

Lean verifies a finite arena for the standard empty-board opening, including jump priority, wall conflicts, both route checks, and wall inventory preservation. Every live legal position admits a pawn move. A finite winning strategy has a minimal-rank certificate, and the complement of either winning region supplies a positional safety certificate. The outcome classification of the root stays open. [Arena](StandardQuoridorArena.lean) · [Arena log](StandardQuoridorArena.log) · [Certificate results](03-root-certificates-minimal-rank.log)

The first frozen browser strength cohort finished 2–4 against the deployed Pages engine, with no unfinished games or engine errors. The cutoff fired on six moves in one game, and all measured moves fit the 1,200 ms clock. The two release-gate cohorts have not been passed. The reserved openings stay sealed. Held-out report (local experiment) · Independent replay (local experiment)

The isolated desktop Edge test exercised the endgame cutoff through import, AI turn dispatch and rendering. All eligible experimental turns applied a legal move within 1,200 ms in this sample. Warm proof hits applied at a 60 ms median compared with 108 ms in the comparison arm. Warm misses had a roughly 13 ms median increase. Desktop report (local experiment)

A local web-AI prototype applies the zero-defender-stock theorem to the existing pawn tablebase. It verified 37 wins in 48 wall-heavy seed positions and measured a 4.70 ms p95 in a headless Edge microbenchmark. The related archived Expert-game audit found one different move in 36 games, outside the lost and unfinished cases. Held-out strength remains unverified. Prototype and evidence (local experiment)

An optional robust hidden-wall check now permits an attacker placement after omitted defender placements when compatibility and both goal routes hold across all represented boards. Lean verifies the reachability lemma. A standard-reachable position at e6/d3 with B to move and reserves (6,1) now has an eight-half-turn A win certificate using this action. A full-rule replay independently expands the policy into 2,608 actual states and checks five concrete instances of an attacker wall following a hidden reply. The standard opening and six V(c,8) wall-cut descendants remain open. [Proof, concrete replay, and search diagnostics](robust-hidden-wall-standard-proof.md)

Lean 4.32 verifies `hidden_deletions_tree_eq` in PawnWallEnvelope.lean: adding history-dependent hidden edge deletions outside the finite-horizon pawn footprint preserves the whole pawn-action tree, including jump-priority reads. The conservative attacker-wall solver regenerates the six-ply (7,7) fixture with independent replay of 12,461 projected states and two tampering checks; a synthetic local fixture also replays a policy using one attacker wall. Independent review supplies the remaining finite-horizon lifting argument for this restricted solver. Attacker walls are disabled after the first hidden defender-wall pass. On the six V(c,8) wall-cut descendants, five 17-ply searches hit the 30,000-node cap; one exhausted its projected search without an A win within that horizon. None decides a full-game outcome. See [formal and solver audit](adaptive-wall-envelope-attacker-regression.md).

An experimental alternative now tracks exact sets of hidden layouts and checks wall routes in each member. The standard-opening prefix `e2, hidden` reaches 80 distinct compatible one-wall layouts. It rejects H(b,1) as an attacker action because it conflicts in one of those layouts. Two hidden placements on the corresponding pawn prefix represent 3,062 distinct layouts. The independent checker replays the transition tests and short wins. It also reproduced the e6/d3 eight-half-turn policy across 105 hidden wall observations. All six targeted V(c,8) descendants capped. [Exact hidden-layout solver](frontier-exact-belief.md) · [Eight-half-turn verification](frontier-exact-belief-standard-race-verification.json)

## Latest local roof branch (2026-11-27)

After the Stage 84 V(c,7)/V(c,8) replies, A's only legal pawn moves are d7 and e8. Each of these four starts has a replayed legal B counterwall that deletes the displayed shortest route, increases A's static distance by four, and leaves B's distance at 12. This is a checked counterexample to those fixed routes only, not to adaptive play or a local win policy. The prior one-wall repair scan's negative certificate language is narrowed: it counts all compatible placements as attacks, including some that may be illegal for B due to route loss. The bounded full-rule searches returned unknown. [Detailed note and verifier](roof-vc78-adaptive-counterwall.md).

## Latest local roof result (2026-11-27)

Stages 253–256 close **all 40 exact H(b,7) or H(c,7) cuts** after the H(d,5) c6 approach with one earlier B placement V(b,6). A takes c7 on 57 and B cuts on 58. The cut confines A to c6/c7 within rows 6–9, so a win has to leave that strip. A plays V(b,3) on 59. A wins by 79 in 17 positions and by 83 in the three near-contact positions b3, c4 and d3. Those bounds concern H(b,7). The separate H(c,7) replay checks 81,249 transitions and certifies all 20 additional wins by 83. These are the only walls cutting c7–c8. The remaining B replies to c7 need coverage. [Theorem and replay](255-vd4-hb7-cut-complete.md)

Stages 247–252 verify a western approach after V(d,4) at half-turn 42. Use H(d,5) on 43 and d4–d3–c3 on 45–49. If H(c,3) is absent after 50, take c4–c5–c6 by 55. If it is present, take b3–b4–b5–b6 by 57. These entries cover every legal B continuation. When B has exhausted its stock, the b5 decision yields a full-rule A win by 69 and the c6 decision yields one by 83. The positive-stock c6 and b6 layers still need finishes. H(d,3) and H(d,4) still need a universal approach. [Proof and replay](250-vd4-locked-western-entry.md) · [Sixth-rank envelopes](251-vd4-sixth-rank-entry-check.json)

Stages 233–244 close **86 of 89** immediate replies at d5/g4 after half-turn 41 with B to move and stocks (4,4). The two-spend retreat and blocked-retreat policies complete all four pawn replies. The 79 new wall-first replies reuse the same c5 envelope by taking the first step of B's reference walk as the pawn-first entry. H(d,3), H(d,4), and V(d,4) still require a continuation after blocking V(d,3). [Theorem, exact scope and replay chain](244-d5-wall-first-stock-transfer.md)

Stages 227–232 close the entire 222,734-position far three-spend envelope at c5 by 83. The one-guard and shared-pair policies reduce the residual to 465 positions. Exact replays and shared last-wall trees cover all of them. For the g5 and h4 replies the remaining obligation is the B wall response in the two-spend layer at h8 or i7 after the Stage 219 b5, c6 or H(a,8) action. [Complete proof and replay chain](232-d5-far-three-spend-complete.md)

Stages 224–226 close the far three-spend V(a,7) family by 71. The route tree handles all layouts without V(b,5). The V(b,5) cut has 213 exact all-reply certificates by 69. The next targets are other west-guard obstructions and the B wall replies in the two-spend layer. [Theorem and reproducible checks](226-d5-far-va7-composition.md)

Stages 221–223 close 167,925 of 222,734 legal far three-spend positions at c5 by 81 whenever adjoining H(a,7) and H(b,8) retains compatibility and both routes. The complementary cases have four geometric conflict labels or the route obstructions H(c,7), V(a,8), V(b,7), and H(c,5)/V(b,6). The two-spend wall responses remain open. [Quantifiers, proof and replays](223-d5-far-guard-pair-coverage.md)

Stages 219–220 classify the two-spend c5 positions with B at h8 or i7. All 6,109 positions either have checked wins for every B pawn answer to the prescribed A action or belong to the 18 exact positions closed against every B reply by 73. The next obligation is the B wall replies in the 6,091 transfer positions. [Proof and replays](220-d5-two-spend-pawn-routing.md)

Stages 216–218 settle all 80 legal c5/i8 layouts with one B wall spent by 77. This completes the one-spend layer for g5 and h4 in the half-turn-41 d5 frontier. The remaining extra squares are h8 and i7 at two spends, and g8, h7 and i6 at three spends. [Proof and replays](218-d5-i8-one-spend.md)

Stage 215 closes g3 at the half-turn-41 predecessor by 91. The protected c5 approach preserves the Stage 156 f4 projection for every live g3 layer. The wider spent-four route tree covers g3, g5 and h4 by 77. In the g5/h4 live layers the only extra B squares are i8 with one early wall, h8 and i7 with two, and g8, h7 and i6 with three. Five of 89 immediate replies are certified. [Proof and replay](215-d5-c5-pawn-approach.md)

Stage 214 moves back to half-turn 41 at d5/g4 with stocks (4,4) and B to move. Four of the 89 immediate replies are full-rule A wins. They are H(c,3), V(e,3), f4 and V(d,3). Swapping the first two wall placements gives exact equality for V(e,3). The V(d,3) reply uses the Stage 156 continuation with reserves favoring A. The checker also verifies 152 conditional wall-order matches. Next use the protected c5 approach for the other pawn replies and the wall-spend layers. [Proof and replay](214-d5-early-wall-order.md)

Stages 209–213 prove the full H(c,3) branch. From d5/g4 at half-turn 42 with stocks (4,3), A plays V(e,3) and wins by 91 across all 76 wall replies and four pawn replies. The direct pawn-first finishes use the protected b5–b6 edge, a 52,826-position two-wall envelope with 35 exact residual proofs, and two spent-wall route trees. The next predecessor has B to move after A d5 on half-turn 41. [Full theorem and replay chain](213-ve3-frontier-composition.md)

Stages 206–208 close immediate H(a,7), V(b,5), and V(b,6) by 83, 83, and 79. The c6 transfer covers the early H(a,7) case through 3,992 matched pawn replies and a spent-wall route tree. The composition checks all wall spends in both b5 approaches. Thirty-three of 80 immediate replies to V(e,3) are now certified. [Proof and replays](208-ve3-early-wall-composition.md)

Stage 205 reuses the verified stock-three strategy for all pawn replies after A b6 at the 3,502 unmatched one-spend b5 arrivals. All 10,802 pawn replies transfer by exact state equality. B's wall replies after b6 leave one live B wall and are the next proof obligation. [Transfer theorem and replay](205-ve3-one-spend-b6-transfers.md)

Stages 203–204 close all twenty direct b5 arrivals with stocks (3,3) by 75. The A b6 certificate covers all 1,591 B replies, including the 20 H(a,7) cuts and the b5 contact reply from b4. Reuse these exact children for arrivals with one wall spent. Two and three spent walls on the direct path retain separate obligations. [Proof and replay](204-ve3-three-stock-direct-b5.md)

Stages 201–202 cover every pawn-first H(e,4) detour. After any of f4, g3, g5 and h4 at half-turn 44, B's H(e,4) reply to A e5 gives A a full-rule win by 79. The pooled b5 projection has 19, 19 and 18 defender squares with zero, one and two spends after H(e,4). The direct routes with no immediate H(e,4) still require their own continuation. [Proof and certificate replays](202-ve3-pawn-first-he4.md)

Stage 200 completes all 16 row-1 wall replies by 75, for 30 of 80 exact A wins at the V(e,3) frontier. For the four pawn-first replies, exact one-spend matching verifies 2,142 of 5,644 direct b5 endpoints and 72 of 73 detour endpoints. The remaining detour endpoint is b5/b3 after g5, e5, H(e,4). The zero-, two- and three-spend layers retain their own obligations. [Full scopes and replay](200-ve3-pawn-first-one-spend.md)

Stage 199 adds full-rule wins after H(b,7), H(b,8), H(c,7), V(b,4), V(b,7), and V(b,8), each by 83 or earlier. Fifteen of 80 replies to V(e,3) are accounted for by these and earlier proofs. The H(e,4) detour finishes after H(a,7), V(b,5), or V(b,6), with their direct live-stock branches still open. [Proof scopes and replay](199-ve3-ha7-and-west-wall-frontier.md)

Stage 198 certifies both b5 exits after immediate H(a,1), H(a,8), and V(a,7), with respective full-rule deadlines 75, 83, and 71. H(a,7) is covered after the H(e,4) detour by 77. Its direct approach still needs a live-stock finish. Nine of 80 immediate replies to V(e,3) are closed. [Proof scopes and replay](198-ve3-two-entrance-finishes.md)

Stages 196–197 close H(c,5), H(d,5), H(e,4), and V(d,5) by 75, for six full-rule wins among the 80 replies to V(e,3). Every other immediate reply now admits an adaptive b5 transfer. Start e5, then detour back through d5 and d4 if B immediately plays H(e,4). Reach b5 by 59 without the detour or by 63 with it. The remaining obligation is to finish from those b5 arrivals across their wall layouts and reserves. [Full proof scopes, exact policies and transfer replay](197-ve3-adaptive-b5-frontier.md)

Stage 195 settles immediate H(f,4) after V(e,3) in full play. The protected approach reaches b5 by 59. Eighteen exact b5 policies, 1,292 wall–pawn transfers, and the spent-wall route trees cover every continuation by 75. Two of the 80 immediate replies to V(e,3) now have complete proofs. [H(f,4) proof and replay](195-ve3-hf4-continuation.md)

Stages 193–194 enumerate the 80 B replies to V(e,3) at half-turn 43. The 75 delayed V(d,4) transpositions inherit Stage 192 when B chooses that wall after A:d6. The immediate H(c,5), H(d,5), H(e,4), H(f,4), and V(d,5) replies allow a protected transfer to b5 by 59 and win by 73 whenever B has no walls left after 60. Live-stock b5 finishes are the next target, starting with H(f,4). [Frontier, counterexamples and replay](194-ve3-route-frontier.md)

Stages 186–192 settle the exact d5/g4 position after H(c,3), V(e,3), V(d,4) at half-turn 44 with A to move and stocks (3,2). A plays d6 and wins by 91 against all 77 immediate B replies. The replay covers 5,294 e5 entrances, 138 distinct spent layouts, eight one-wall e6 positions, and the immediate V(d,6) at d6. The next frontier is B's alternatives to V(d,4) on half-turn 44 after A plays V(e,3). [Proof and reproducible replays](192-d6-d5-east-composition.md)

Stage 185 covers 30 east-side B squares at e5 and up to two already-added walls, provided existing additions and B's remaining reserve total two. The bound is 42 half-turns from entry. All 14 pawn–pawn histories after H(c,3), V(e,3), V(d,4), d6 now transfer via e6, e5. Continue with wall interruptions of that approach. [Stage 185](185-d6-e5-entry-region.md).

Stage 184 composes a full-rule win from e5/f5 at half-turn 49 with B to move and stocks (3,2). A finishes by 91. Stage 183 checks all 80 replies to the b6/b5 contact and Stage 184 checks 155 remaining b6 arrivals. The current problem is entry into e5 after H(c,3), V(e,3), V(d,4). [Stage 184](184-d6-f5-contact-composition.md).

Stages 180–182 narrow the e5/f5 contact corridor to b4, then b5 or a single b6/b5 state at half-turn 57 with B to move and stocks (3,2). At b5, the verified full-rule finish covers all spent-two cases, 38/39 spent-zero squares and all final wall replies after A b6 in the spent-one family. Open are the b6/b5 B-turn state, the zero-spend b5/b4 A-turn state and the spent-one pawn destinations b4, b5, c4. [Stages 180–182](182-d6-contact-exit-continuations.md).

Stage 179 checks the exact e5/f5 neighbor with stocks (3,2). B's diagonal e4 blocks the fixed corridor move. A can force arrival at b4, b5 or c4 by half-turn 61 with an adaptive jump through each occupied corridor square. Apply the criterion to the other nearby defender states and check the arrival continuations. [Stage 179](179-d6-contact-corridor.md).

Stage 178 settles the e5/g4 position after half-turn 49 on the H(c,3), V(e,3), V(d,4) line. A wins by 79 against every legal reply with reserves (3,2). Stage 177 covers zero early walls. Stage 178 covers one using 1,390 transpositions and ten last-wall route nodes. The immediate obligation is transport to the other e5 arrivals and entry histories. [Stage 178](178-d6-hc3-corridor-composition.md).

Stage 176 gives a protected b5 corridor from e5/g4 in the exact H(c,3), V(e,3), V(d,4) descendant with stocks (3,2) at half-turn 49. A reaches b5 by 63 against every reply and wins by 77 if B spends both walls by 64. Continue with the zero- and one-spent branches and the entry to e5. The bounded Stage 175 c5 approach probe left all four blockers open. [Stage 176](176-d6-hc3-b5-corridor.md).

Stage 174 checks A d5 before V(d,3) after the early V(c,4). The c5 approach works against 85 of 89 replies. H(c,3), H(d,3), H(d,4) and V(d,4) are the four remaining approach obligations. After H(c,3), V(d,4) refutes the fixed V(e,3), d4–e4 repair. Other c5 arrival continuations still need coverage. [Stage 174](174-d6-d5-first-seam.md).

Stage 173 proves that B's first g4–f4 step after up to four seam walls can move to the beginning of the wall block. Exact state equality transfers the Stage 156 win. Lean and Mathlib verify the reachability conditions, and exact replay checks the five wall counts and all 76 one-wall cases. [Stage 173](173-seam-first-pawn-rotation.md).

Stage 172 verifies d6/g4 transfers for 87 wall-then-f4 histories and 7,264 two-wall-then-f4 histories. With preemptive V(d,3) after V(c,4), 82 of 84 replies allow a protected c5 approach. H(c,5) and H(d,5) stop d5, and H(e,5) cuts the proposed H(c,5) bypass. The active scope is the V(c,8) d6/g4 predecessor. [Stage 172](172-d6-commutation-seam.md).

Stage 170 composes a full-rule A win at d5/f4 after half-turn 41, with B to move and stocks (4,5). All 95 actions are covered by half-turn 91. Stage 169 closes the final sixteen two-wall pairs. The active V(c,8) step is the d6/g4 predecessor after half-turn 39. [Stage 170](170-d5-composition.md) · [Stage 169](169-d5-adaptive-residual.md).

Stage 168 certifies 78 more d5 layouts, including both c5 double cuts. H(c,5)/V(b,4) uses V(d,3) and finishes by half-turn 67. H(c,5)/V(b,5) uses c4 and finishes by 65. Coverage is 3,874 of 3,890 layouts and 80 of 95 initial replies. The next V(c,8) work is the 16 residual pairs. [Stage 168](168-d5-exact-residual.md).

Stage 167 adds 314 wins from the major H(a,7), H(b,8), H(d,5), and V(b,6) families. The d5 two-wall frontier has 94 exact layout obligations. [Stage 167](167-d5-four-major-references.md).

Stage 166 adds 423 d5 wall-pair wins by half-turn 61 and reduces the open set to 408. The major residual wall families are H(a,7), H(b,8), V(b,6), and H(d,5). [Stage 166](166-d5-more-reference-walls.md).

Stage 165 covers 149 more d5 wall pairs by moving to c6 after V(b,4) or V(b,5). The 831 remaining pairs include two that also cut c5–c6 with H(c,5). [Stage 165](165-d5-c6-wall-transfer.md).

Stage 164 adds 443 pair certificates using six references with one early wall and the exact V(a,7) result. The d5 wall-pair continuation is covered on 2,910 of 3,890 layouts. [Stage 164](164-d5-reference-wall-transfer.md).

Stage 163 transfers one b5 policy to 2,467 of 3,890 distinct layouts after two B walls around c5. The remaining 1,423 layouts have recorded failure reasons for the sufficient test. [Stage 163](163-d5-hidden-pair-transfer.md).

Stage 162 proves the full-rule win after V(a,7) at d5. With the four pawn replies and V(c,4), six of 95 initial replies have complete certificates. [Stage 162](162-d5-va7-first-win.md).

Stage 161 covers every delayed V(c,4) reply after c5. The seam certificates transfer after V(d,3) in eighty histories. Four blocked repairs use b5, and the remaining history already has V(d,3). [Stage 161](161-d5-delayed-seam.md).

Stage 160 transfers all 352 pawn replies after any of the ninety remaining first walls at d5 and A c5. The 7,865 wall–wall sequences under this continuation remain open. [Stage 160](160-d5-wall-pawn-transposition.md).

Stage 159 closes V(b,4) and V(b,5) after c5 in the three remaining pawn histories. All four pawn replies to d5 now have full-rule wins by half-turn 61. Stage 156 adds V(c,4), leaving ninety initial wall replies. [Stage 159](159-d5-pawn-menu-complete.md).

Stage 158 verifies 84 more observations after c5 in the three pawn branches. The only remaining observations there are the V(b,4) and V(b,5) cuts of c5–b5. [Stage 158](158-d5-b5-common-routes.md).

Stage 157 starts the predecessor analysis by covering all immediate pawn replies and five wall replies after c5 when B first chooses f3, f5, or g4. The three pawn entries at d5 still require the other c5 wall replies. [Stage 157](157-d5-pawn-reply-continuations.md).

Stage 156 combines all five early wall counts and proves a full-rule A win from the exact V(c,4) seam cut on half-turn 42. A wins by half-turn 91. The other 94 replies at the d5 predecessor remain the next frontier. [Stage 156](156-seam-full-coverage.md).

Stage 155 closes every three-early-wall arrival containing V(b,5). Three Stage 117 transfers and thirteen direct-route certificates complete the residual cases. [Stage 155](155-seam-vb5-illegal-ha8.md).

Stage 154 closes all three-wall layouts containing both V(b,4) and H(c,5). The remaining seam obligation has V(b,5) and an illegal H(a,8) placement. [Stage 154](154-seam-joint-cut-transfer.md).

Stage 153 covers every three-early-wall V(b,5) position where H(a,8) is legal. The pawn reply transfers to Stage 123 and the last-wall reply is checked on six reference boards. [Stage 153](153-seam-vb5-ha8-transfer.md).

Stage 152 transfers the complete two-wall certificates when B moves its pawn and uses Stage 151 after the last-wall reply. This leaves three-wall layouts with V(b,5) or with both V(b,4) and H(c,5), subject to earlier guard coverage. [Stage 152](152-seam-three-wall-transposition.md).

Stage 151 closes the final B wall reply after a legal b5 or c6 from the three-early-wall seam frontier. A then uses only pawn moves and wins by half-turn 81. The pawn reply retaining one wall still needs coverage. [Stage 151](151-seam-last-wall-transfer.md).

Stage 150 covers every four-early-wall history in the V(c,8) seam by half-turn 77. A uses only pawn moves after c5. Exactly three early B walls is the remaining wall-count case for the seam. [Stage 150](150-seam-four-early-walls.md).

Stage 149 settles five three- and four-wall seam families by half-turn 73. An early wall that cuts the current route selects a child with a larger recorded wall subset. The 28 checked nodes cover every legal extra early placement in these families. [Stage 149](149-seam-early-wall-cores.md).

Stage 148 completes the V(c,8) seam frontier with exactly two early B walls. All 3,139 projected layouts have full-rule wins by half-turn 91. The next seam obligation is B spending three or four walls during half-turns 44–54. [Stage 148](148-seam-two-wall-complete.md).

Stage 147 covers 961 more V(c,8) triples with a sixteen-plan menu and raises coverage to 3,134 of 3,139 layouts. The remaining triples are H(a,8)/V(b,7)/V(d,5) and H(a,8)/V(b,8)/V(d,5). [Stage 147](147-seam-b5-route-menu.md).

Stage 146 closes the final three H(a,7) triples in the V(c,8) seam. Exact histories replay to half-turn 56 with stocks (3,1), and A wins by 81 for every eligible B square. The remaining 963 triples omit H(a,7). [Stage 146](146-seam-ha7-complete.md).

Stage 145 closes 282 additional H(a,7) triples and 146 parent pairs. Coverage rises to 2,652 of 3,139 layouts. Three H(a,7) triples and 963 others remain. [Stage 145](145-seam-ha7-contact-repairs.md).

Stage 144 resolves 71 more H(a,7) triples and completes 64 parent pairs. H(a,8) handles the V(b,6), H(a,7), V(b,8) triple by half-turn 81. Coverage is 2,506 of 3,139 two-wall layouts. [Stage 144](144-seam-ha7-triples.md).

Stage 143 closes 70 V(c,8) triples containing V(b,6) and H(a,7) by half-turn 81. This completes 67 parent pairs and lifts two-wall coverage to 2,442 of 3,139. The remaining triple in this family already contains V(b,8). [Stage 143](143-seam-ha7-vb6-transfer.md).

Stage 142 covers all three B pawn replies and five first walls at the c4/c3 west arrival. Every covered continuation finishes by half-turn 73. The 76 other first wall replies still need coverage. [Stage 142](142-vc7-c4-c3-continuations.md).

Stage 141 closes the c6/c5 contact after half-turn 57. A wins by half-turn 73 against all 85 legal B replies using the actual stocks (3,4). This covers B c5 at the earlier c4/c3 arrival. Other first replies there remain. [Stage 141](141-vc7-c6-c5-complete.md).

Stage 140 covers 81 of the 85 B replies at c6/c5 after half-turn 57, each with an A win by half-turn 73. The four remaining walls are H(b,7), H(b,8), V(b,6), and V(b,7). [Stage 140](140-vc7-c6-c5-frontier.md).

Stage 139 verifies a full-rule A win by half-turn 71 from the c6/c7 contact at half-turn 58. The c8 jump forces H(b,8) to stop the immediate finish. A plays b8 and repairs V(a,8) with V(b,7). The next obligation is coverage of the other B replies after A jumps from c4 to c6. [Stage 139](139-vc7-c8-contact.md).

Stage 138 verifies full-rule A wins by half-turn 75 at c4 with B at e3, e4, e5 or f4. Together with Stage 137, five of the eleven pawn-only approach arrivals have full-rule wins. Six close western arrivals and the earlier wall branches remain. [Stage 138](138-vc7-west-c4-east-family.md).

Stage 137 proves an A win by half-turn 75 from the c4/d5 arrival after V(c,5) and V(d,5), covering all 80 legal first replies. V(a,7) handles d4 and b4 handles H(b,7). [Stage 137](137-vc7-west-c4-d5-win.md).

Stage 136 closes the west crossing in both remaining V(c,2) positions. All 80 such obstructions now have a finite crossing policy. The two last cases take at most fifteen and nineteen A actions. The next obligation is to prove a win from their western arrivals and from the unobstructed arrivals. [Stage 136](136-vc7-vc2-crossings-complete.md).

Stage 135 covers 78 of 80 exact d3 arrivals blocked by V(c,2). All 78 force a west crossing within four A actions. The extra wall is H(c,3) or H(d,3) in the two remaining positions, with B at d4 and stocks (3,2). [Stage 135](135-vc7-vc2-reroute.md).

Stage 134 proves that the only d4 obstruction to the immediate west crossing is V(b,4), H(c,3), H(c,4). Both legal orders reach the Stage 133 win. At d3 a blocked crossing requires V(c,2). The next obligations are the V(c,2) reroute and the western arrival finishes. [Stage 134](134-vc7-crossing-obstructions.md).

Stage 133 verifies an A win from the exact Stage 132 V(b,4), H(c,3), H(c,4) blocking history. All 71 replies to e4 and the ensuing eastern and western approaches are covered. The win arrives by half-turn 93. [Stage 133](133-vc7-vc5-blocking-history-win.md).

Stage 132 checks all 6,451 pairs of B replies to V(d,5) and d5 in the remaining V(c,7) d6 branch. A reaches d4, d3 or c4 on half-turn 53. The legal V(b,4), H(c,3), H(c,4) defense leaves A at d4 with every pawn move east after half-turn 54. [Stage 132](132-vc7-d6-lower-fork.md).

Stage 131 covers six more replies at d6 in the V(c,7) history. Coverage is 92 of 93 by half-turn 65. V(c,5) cuts the direct crossing and is the sole outstanding reply. [Stage 131](131-vc7-d6-six-repairs.md).

Stage 130 verifies 86 of 93 first replies at d6 after half-turn 47 in the V(c,7) history. H(b,5) handles 83 and the checked continuations finish by half-turn 65. The unresolved replies are d4, c5, H(b,8), V(a,8), V(b,5), V(b,6), and V(c,5). [Stage 130](130-vc7-d6-partial.md).

Stage 129 closes the c6 predecessor in the V(c,7) history. A wins by half-turn 65 against all 92 first replies, using V(a,7) after 84 of them. The next obligation is the d6 position on half-turn 47. [Stage 129](129-vc7-c6-complete.md).

Stage 128 closes all 93 replies after A b6 on half-turn 51 in the V(c,7) history. A wins by half-turn 65. Stage 127 covers 90 replies with the b7 continuation. H(b,5) and V(a,7) handle the final three. The next predecessor is the B turn after A c6 on half-turn 49. [Stage 127](127-vc7-b6-transfer.md) · [Stage 128](128-vc7-b6-complete.md).

Stage 126 closes both remaining c6 wall triples and all 75 layouts assigned c6. The exact approach audit covers 19,314 states across the close defender cases and verifies a worst-case finish by half-turn 91. The full-rule two-wall count is 2,375 of 3,139. All 764 outstanding layouts use b5. [Stage 126](126-seam-c6-complete.md).

Stages 124–125 close 72 of the 75 projected two-wall layouts starting c6. The two remaining third-wall groups both have V(b,4) and V(b,6) and one of H(b,7) and H(c,7). The full-rule count across all two-wall families is 2,372 of 3,139 projected layouts. [Stage 124](124-seam-c6-hidden-wall-transfer.md) · [Stage 125](125-seam-c6-extra-wall-repairs.md).

Stage 123 closes all 73 layouts assigned H(a,8) and raises unrestricted coverage to 2,300 of 3,139 projected two-wall layouts. Stage 122 groups the 764 unresolved b5 layouts by the wall triple after the immediate reply and leaves 1,389 open groups. Another 75 layouts use c6 and still require coverage of immediate third walls. [Stage 123](123-seam-ha8-two-wall-win.md) · [Stage 122](122-seam-three-wall-transpositions.md).

Stage 121 verifies twelve additional two-wall layouts using alternate routes on the actual board after an immediate third B wall. Full-rule coverage is 2,227 of 3,139 projected layouts. [Stage 121](121-seam-local-alternate-routes.md).

Stage 120 verifies 2,058 of the 2,834 projected two-wall layouts starting b5. An exact route check can certify legal A placements when an early wall cuts a recorded detour. Including Stages 105 and 117, 2,215 of 3,139 projected two-wall layouts now have full-rule wins. [Stage 120](120-seam-exact-leaf-transfer.md).

Stages 118–119 close the immediate third-wall obligation for 1,333 of the 2,834 projected two-wall layouts using b5. A bypasses the corner through c8–c9 to preserve both routes when placing V(b,8) after H(a,7). Stage 113 covers the immediate pawn reply in these layouts. With Stages 105 and 117, overall unrestricted coverage is 1,490 of 3,139 projected two-wall layouts. [Stage 118](118-seam-hidden-wall-family.md) · [Stage 119](119-seam-pocket-transfer.md).

Stage 117 proves unrestricted A wins from the four exceptional two-wall layouts of Stage 113. It checks 287 immediate third-wall observations and extends the b7 finish to cover 18,712 additional layout-and-square pairs in the d4 branch. The larger transfer families still need immediate third-wall coverage. [Stage 117](117-seam-four-two-wall-wins.md).

Stage 116 closes the remaining c4/d3 contact after H(c,5) and V(b,4). The full-rule win finishes by half-turn 87. Stock-sensitive projection verifies the b7 continuation over 907 one-wall and 22,047 zero-wall cases. Every projected two-wall layout now has a continuation after each immediate B pawn reply to its prescribed A action. The immediate third B wall remains open in the conditional branches. [Stage 116](116-seam-d3-full-win.md).

Stage 115 resolves the approach through the remaining c4/d3 contact. A forces b7 with B nonadjacent, or wins, within eleven half-turns. A uses no walls. Finishes from the b7 arrivals remain open. [Stage 115](115-seam-d3-lower-crossing.md).

Stages 113–114 cover every immediate B pawn reply to a prescribed A action in 3,138 of the 3,139 projected two-wall seam layouts. With H(c,5) and V(b,4) present, c4 covers every pawn reply except the reachable contact at c4/d3. The immediate B wall replies still need coverage in the conditional branches. [Stage 113](113-seam-two-wall-pawn-transfer.md) · [Stage 114](114-seam-two-wall-pawn-repairs.md).

Stage 112 closes the last one-wall seam layout, V(b,6), through 143 checked replies after an adaptive H(c,3) or V(b,8) repair. Stages 106–112 now cover all arrivals with at most one early B wall through half-turn 54, with a uniform deadline of half-turn 79. Uncovered arrivals with two or more early B walls are the next seam obligation. [Stage 112](112-seam-vb6-final-one-wall.md).

Stage 111 closes the one-wall V(b,4) seam layout. A plays c6, then b6 except against H(a,7) or V(b,6). The checker covers 6,122 second-reply observations and proves a win by half-turn 71. V(b,6) is the last open one-wall layout. [Stage 111](111-seam-vb4-win.md).

Stage 110 closes the one-wall V(b,5) seam layout. H(a,8) wins by half-turn 77 and H(b,7) repairs the exceptional H(c,5) reply. The checker covers 1,148 exact replies to that repair and an adaptive five-exchange pawn-contact branch. Coverage is 80 of 82 one-wall layouts. [Stage 110](110-seam-vb5-west-detour.md).

Stage 109 closes the one-wall H(d,5) seam layout by half-turn 77. After b5, H(a,7), V(b,8), and V(b,4), the checker handles contact at d3 or d5 with a late H(c,3) placement. Coverage is 79 of 82 one-wall layouts. [Stage 109](109-seam-hd5-contact-repair.md).

Stage 108 closes three of the seven unresolved one-wall seam layouts. After H(a,7) cuts the b5 strategy, use H(c,5) when the early wall was H(d,7) or V(d,6), and V(b,8) when it was V(d,5). The repairs verify 218 second-reply observations. The four outstanding one-wall layouts are H(d,5), V(b,4), V(b,5), and V(b,6). [Stage 108](108-seam-three-one-wall-repairs.md).

Stage 107 verifies a full-rule win by half-turn 79 for 75 of the 82 projected one-wall seam layouts. V(b,4) and V(b,5) forbid b5. After H(d,5), H(d,7), V(b,6), V(d,5), or V(d,6), b5 covers every first reply except H(a,7). [Stage 107](107-seam-one-wall-transfer.md).

Stage 106 closes the seam family with no B walls spent through half-turn 54. A b5 wins from all nineteen projected B squares against full future play by half-turn 71. The continuation uses 84 first B observations and 77 second observations in the H(a,7) branch. [Stage 106](106-seam-pawn-approach-win.md).

Stage 105 closes every seam arrival with exactly two B walls spent through half-turn 54 and at least one roof guard. It classifies eight alternatives that prevent the missing guard and verifies a pawn-only finish against all future walls in each. The same routes cover several families of three- and four-wall arrivals with a listed blocker. [Stage 105](105-seam-two-wall-guard-classification.md).

Stage 104 covers the Stage 100 seam arrival with exactly one of H(a,7) and H(b,8) in place on half-turn 54 when A can legally place the other. Complete the pair on half-turn 55 and win by half-turn 79. The checker includes 157 combinations of route choice, stock and projected B square and 426 exact replies in the d4 pawn-contact branch. The remaining seam cases have no guard or a guard that A cannot complete. [Stage 104](104-seam-complete-one-guard.md).

Stages 102–103 cover both guards already placed. Stage 102 checks 820 immediate replies from eleven projected B squares when B's only approach walls were the guard pair. Stage 103 allows both guards by half-turn 54 with arbitrary extra B walls and wins by half-turn 77. [Stage 102](102-seam-west-roof-win.md) · [Stage 103](103-seam-guarded-continuation.md).

Stage 101 proves a clock at the Stage 100 c5 arrival. If B placed w walls during the seam approach, B has ordinary distance at least 13+w and needs at least 11+w further B turns if A stays on columns b/c in rows 5–8. The checker relaxes all post-arrival jumps to open two-edge paths through the allowed A squares. A finish policy for every arrival layout remains open. [Stage 101](101-seam-exit-clock.md).

Stage 100 gives a full-rule arrival policy against the V(c,4) reply at d5. A V(d,3), d4, d3, c3, c4, c5 reaches c5 on half-turn 53 against all defenses, with B still east of the crossing. The repair leaves A with three walls. Coverage of the possible layouts after arrival is the next obligation. [Stage 100](100-d5-seam-transfer.md).

At d5 on half-turn 41, V(c,4) is the only immediate B reply forbidding c5. The resulting layout protects d3–c3 and c4–c5 whenever either pawn is in columns d–i on rows 3–8. The remaining route edges and the earlier universal d5 frontier are still open. [Stage 99](99-d5-seam.md).

Stage 98 closes c5 after half-turn 43 with B at e4 and stocks (4,5). Every one of 95 B replies is covered, within eighteen half-turns from B to move. The V(b,4) and V(b,5) walls are answered by c6 and verified contingent repairs. The next predecessor is B to move after d5, with B=f4. [Stage 98](98-c5-complete.md).

Stages 95–96 cover 93/95 B replies at c5 after half-turn 43 in the V(c,8) history with B=e4 and stocks (4,5). A wins within seventeen half-turns after each covered reply. The b5 transfer and c6 bypass cover 91 replies. V(b,8) after H(d,5) and H(a,8) after V(b,6) add two. V(b,4) and V(b,5) close c5–b5 and remain open. [Stages 95–96](96-c5-coverage.md).

Stage 94 verifies all 95 B replies at the V(c,8) b5 position after half-turn 45, with B at d4 and stocks (4,5). A wins by half-turn 61. V(a,7) with the b-file shaft covers 89 replies. Five other walls admit direct routes, and H(a,7) is answered by V(b,8), followed by checked continuations after all 88 B replies. The next predecessor is B to move after c5, with B=e4. [Stage 94](94-b5-complete.md).

Stage 93 completes all 95 legal B replies to b6 in the V(c,8) history. A wins within 16 half-turns from B to move after half-turn 47 with A=b6, B=c4 and stocks (4,5). After H(a,7), A c6 covers 91 replies using a c7 transposition in the final case. After V(b,6), A V(a,7) protects b7–b8–b9 using B route legality. The next predecessor is B to move after A b5 with B=d4. [Stage 93](93-b6-complete.md).

Stage 92 verifies 93 of 95 B replies at the V(c,8) b6 position, with a bound of fifteen half-turns after the reply. H(a,8) and H(d,7), in either order, allow the H(b,7) repair and a finish via a7 and c8. The remaining H(a,7) and V(b,6) choices both reach the same A-turn position b7/c4 with stocks (4,3) after the other wall. The earlier choice of b7 can also be replaced. [Stage 92](92-b6-wall-pair-repair.md).

Stage 90 moves back to B to move after A b6 and with B at c4. For the V(c,8) history, 90/95 first actions lose after A b7 and the checked adaptation, within thirteen half-turns after B replies. The first V(c,7) transfer covers 6/93. The five V(c,8) gaps are c5, H(a,7), H(a,8), H(d,7), and V(b,6). The c8 check narrows several inner branches without changing the count. [Stage 90](90-b6-b7-policy-transfer.md).

Stage 89 closes both exact b7 positions against all legal B pawn and wall replies. The V(c,7) history covers all 92 replies and wins within 16 half-turns. The V(c,8) history covers all 94 and wins within ten. The remaining H(a,7) cases are repaired by c7 and the route test. In the V(c,7)/H(a,8) line, c7 H(b,7) H(b,5) leads to a protected six-step finish. This closes the b6 A-turn predecessors with B at b4 and the same layouts. Earlier B replies before these b6 positions remain open. [Stage 89](89-b7-full-frontier.md).

Stage 88 adds seven exact seven-half-turn wins. At both b7 positions, complementary H(b,7), H(b,8), or V(a,8) repairs protect the route through a7 and a8. In the V(c,8) history H(c,7) repairs H(a,8) via b8 and c8. The two positions now cover 90/92 and 93/94 immediate B replies under full rules. The three unresolved positions are H(a,7) in both histories and H(a,8) in the V(c,7) history. Earlier deviations from the histories remain open. [Stage 88](88-b7-seven-ply-repairs.md).

Stage 87 closes V(b,7) and V(b,8) at A=b7, B=b4 after the two V(c,7)/V(c,8) histories. The universal repair is V(a,7), b8, b9 in exactly five half-turns. H(c,7) is an additional winning repair in the V(c,8)/V(b,8) case. Together with Stage 86 the two frontiers now cover 87/92 and 89/94 B replies. Explicit defenses delay A beyond five after all remaining replies H(a,7), H(a,8), H(b,7), H(b,8), and V(a,8). Longer continuations and earlier deviations remain open. [Stage 87](87-b7-wall-repairs.md).

In the two exact V(c,7)/V(c,8) histories through A b7 and B at b4, the b8 fork wins after 85/92 and 87/94 B replies. At the seven exceptions common to both histories, a checked wall either forbids b8 or permits B to rule out the five-half-turn deadline after b8. Other A starts at these exceptions remain open. The earlier V(a,5) repair histories also still need universal reply coverage. [Stage 86](86-b7-fork.md).

A concrete B line after either V(c,7) or V(c,8) reaches A=b8, B=c4 with stocks (4,4), despite B cutting the fixed b-file route with H(a,8). From each exact state, A plays c8; the two existing guard walls make every wall that could close c8-c9 illegal, and B cannot reach c9 with a pawn move, so A wins after any legal reply. Independent ranked certificates verify 89 and 91 B replies, respectively. This is a local descendant result only; no universal strategy from the Stage 84 roots is established. [Proof and exact histories](roof-vc78-route-cut-adaptive-win.md). After the V(c,8) repair/g4 line, A has a 7-move shortest route that survives the complete pawn-only B tree (144 states, 218 pawn edges); the five B walls remain open. The corresponding V(c,7) fixed route has a legal pawn-jump obstruction at c7. [Pawn-only audit](roof-vc78-pawn-only-continuation.md). On the V(c,8) route after A:d6, a replayed enumeration of 91 legal B walls finds exactly six that cut the prescribed route: H(c,5), H(d,5), V(c,4), H(b,7), H(c,7), H(b,8). Static distance pairs are recorded; each remains an adaptive-response obligation. [Table and checker](roof-vc8-first-wall-cuts.json). Against pawn-only replies after each listed wall, five of six have a fixed shortest route that wins; H(d,5) has a pawn counterline to its unique shortest route. All remaining B walls stay in scope. A full-rule run at 5,000 nodes/20,000 layouts completed B-win exclusions through 16 and A exclusions through 13–15 plies before caps; the adaptive wall-envelope probe did not produce a positive certificate. [Pawn-only audit](roof-vc8-first-wall-pawn-audit.json). A rank certificate now proves an adaptive A win in the pawn-only subgame after each of the six cuts, within 13–21 half-turns; the H(d,5) fixed-route failure is repaired by adaptation. B still has four walls in the actual game. The corrected root envelopes admit 6–16 compatible hidden slots. Stage 85 lifts the pawn-or-pass policies against any sequence of B walls passing the current suffix test. The six uniform sets have 65–84 compatible slots. At the first B turn the suffix test leaves 4–18 legal wall replies outside its coverage. Lean proves the union rule, including newly enabled diagonals. The masks and diagonal counterexample independently replay. Later wall exits and their composition after previously hidden placements remain open. [Stage 85](85-compositional-wall-masks.md). [Certificate and independent replay](roof-vc8-first-wall-pawn-tablebase-verification.json).

## Verified progress

- Stage 01 gives a unilateral strategy for goal-or-loss termination in at most 3,147 half-turns at the standard opening.
- Stage 02 proves that either player loses the standard opening if committing to never place a wall against an unrestricted opponent.
- Stages 03 and 04 give Lean-checked rank and safety rules and exact reduction by wall layout and remaining inventories.
- Stages 06–08 independently certify a B win within 20 half-turns on 9×9 with one wall each.
- Stage 09 has a Lean arithmetic implication conditional on geometric bounds. Stage 11 independently proves a standard opening ten-turn defense for each player. A forced A win, if present, needs at least 21 half-turns in the worst case. The B bound is 22.
- Stage 12 certifies a prescribed route with remaining enemy walls by screening walls that cut its suffix and using the opponent's distance cone. Its suffix lemma is checked with Mathlib. Two three-half-turn wins survive every response with reserves still present. A separately checked counterexample shows why testing only the initial pawn cell misses a later legal wall.
- Stage 13 independently verifies a reachable draw after all twenty walls. Its exact state is (e4,d2,A). The 34-half-turn history and paired safety policies are stored.
- Stage 14 independently verifies a reachable draw with 19 walls, inventories (0,1), and state (f4,f2,A). The A policy verifier checks all 632 reached B wall exits. The B policy is verified independently. Both draw histories use cooperative prefixes.

- Stage 16 proves a B policy will win against all A pawn choices and off-center walls as long as all e-file vertical edges stay open. It pairs each A wall with a legal B vertical wall and wins by half-turn 36. The required exits for this policy are A's first central horizontal placements. The strip and pawn-round proofs were independently checked.

- Stage 17 supplies a local win test for a protected straight suffix even when the pawns can contact. Both standard-reachable examples were checked, including the endpoint retreat.
- Stage 18 refutes lexicographic vertical reply selection as a full standard-root policy, even if B can do anything after the center is first cut. In the witness A cuts on half-turn 25 and wins on half-turn 29. An independent verifier checked 82 replies and 6,452 second-reply edges. Thus the order of matching walls matters.

- Stage 20 reduces the suffix protection test to a directed graph, verified in Lean with Mathlib. Earliest-arrival search finds every path satisfying the stated static guard and distance cone, with a strict improvement when the contender can use an immediate first step. Stage 19 records bounded diagnostics whose remaining cases are open.

- Stages 21–22 give a B reflection strategy until the first A vertical wall or the first A pawn entry onto row 5. The latter yields a B jump to row 4 and equal reserves on a symmetric horizontal layout. All of these pivot states with zero reserves have a hand-proved B win. Positive reserves and the first vertical wall remain exit obligations.

- Stage 23 gives a reachable positive-reserve pivot where B loses after any pawn response to e6 followed by exact wall reflection.
- Stage 24 independently certifies a B win within 20 half-turns at this pivot under full rules. After e6 only d4 wins for B. Each of the other two pawn replies and 68 wall replies is independently certified as an A win.
- Stage 25 proves by splicing at row 5 that B can legally reflect every central-row-preserving wall. This includes noncentral vertical walls. Mathlib checks the graph splicing implication in Lean 4.32.0. A central vertical wall conflicts with its own reflection.
- Stage 26 refutes unconditional reliance on Stage 25's mirror prefix. A can enclose the reflected pawns in pockets before making first contact at (e5,e6,B) with zero reserves. Both legal B moves then lose to the d-file route. A's witness explicitly begins at the standard empty opening and requires B to mirror before first contact.

- Stage 27 supplies a B preemption on the pocket witness before contact. B wins by entering e5 instead of making the last reflected wall reply.
- Stage 28 gives a static distance-closure win certificate on fixed boards when the opposing stock is zero. The fixed-board distance invariant and termination bound have been checked in Lean. See the parallel results below.
- Stage 29 extends the e-file race to cuts behind B and keeps the 36-half-turn bound. Kepler handles the first live-route cut.
- Stages 30 and 31 give independently verified paired replies protecting e1–e2 after two A walls. Stage 31 permits earlier cuts elsewhere in the e-file while B’s live route remains open.
- Stages 32 and 33 classify geometric neutral protection by gap spacing. Two target gaps at distance one or two can be obstructed by A by its second wall. Spacing at least three gives a reply policy protecting all targets in two paired turns per target, with automatic route legality when both pawns are on e.
- Stage 34 combines the general endpoint guard with the 36-half-turn race. After two answered A wall actions the remaining live-route exits exclude the goal edge.

- Stage 35 supplies independently verified two-reply protection for any one prespecified center-file gap. The verifier covers 120,509 second-wall layouts and 8,676,294 layout and A-cell pairs.

- Stage 36 proves simultaneous route-legal protection from the empty layout at arbitrary pawn coordinates for gaps separated by at least four, and for interior pairs at distance three. Stage 37 closes the remaining boundary and triple cases with independently verified half-board response tables.

- Stage 37 proves the sharp spacing-three classification for neutral paired walls with arbitrary pawn positions. The generator and verifier use only half-board geometry and component preservation.

- Stage 38 gives a hand proof that A can force a legal first live cut at gap 1 or 2 by half-turn 9 under any neutral wall pairing with pawn replies to pawn moves. Three wall-disjoint detours certify the route rule at the cut. The early exit outcomes are open.

- Stage 39 chooses V(f,7) after Maxwell's third A wall and adapts the fourth reply. This permanently leaves at least one upper attack geometrically compatible under further neutral pairing.
- Stage 40 refutes extending that geometric argument to a winning continuation under subsequent lexicographic pairing. For either finishing endpoint guard and the Stage 39 replies, A constructs a six-cell pocket and uses the legal lower cut H(d,2). The surviving upper attack H(e,7) is then illegal, and A wins by half-turn 35 against every B continuation after the cut.

- Stage 41 advances B on A's first three turns and corrects the timing on the fourth only at e4/e6 after exactly one A wall with file e intact. Neutral pairing from that state suffices for a conditional win by half-turn 36. [41](41-advance-on-wall-turns.md) · [Pawn audit](41-timing-correction-audit.json)
- Stage 42 transposes neutral preparation into that wait under a wall rule independent of the on-file pawn positions. With lexicographic replies A reaches the full Stage 18 cut state and wins by half-turn 29. [42](42-timing-correction-transposition.md) · [Full-state check](42-transposition-check.json)

- Stage 43. A legal rear cut implements the timing correction with no neutral waiting phase. The race retains its 36-half-turn bound on histories without a live cut and B spends at most one wall. [43](43-rear-wall-timing-correction.md)
- Stage 44. The first live cut occurs by half-turn 15 without a correction and by 17 with one. Sharp A-wall maxima are eight and five. [Geometry and sharp histories](44-live-cut-frontier-check.json) [44](44-first-live-cut-frontier.md)
- Stage 45. The late-cut tempo budget limits neutral preparation. On the sparse late immediate cuts B can legally break A's e-file sprint. [45](45-late-cut-tempo-and-upper-reply.md)
- Stage 47. Stages 46 and 47 give an A win if B uses at most one further wall at either sparse immediate cut. The e7/e2 case also has an independently verified eight-half-turn certificate. [Frontier solver](frontier-solver.md) [47](47-sparse-low-cut-second-wall.md)
- Stage 48. The uncorrected fast on-file exits with an open remaining A sprint reduce to three wall-free prefixes up to reflection. The added e6/e3 gap-1 seed is in the bounded suite. [48](48-fast-exit-classification.md)
- Stage 49. Under full stocks A maintains a distance margin by sidestepping directly onto a clear adjoining file. An obstruction requires at least two walls in the upper strip. [49](49-full-stock-sidestep.md)
- Stage 50. A forces two upper walls or finishes by half-turn 21 at both Stage 47 seeds. A reactive lower extension handles one explicit second-wall obstruction and forces a third upper wall or a finish by half-turn 25. [50](50-second-wall-recovery.md)

- Stage 51. The additional e6/e3 gap-1 seed forces a second upper wall by half-turn 22 or an A win by half-turn 23. [51](51-deeper-gap1-two-upper-walls.md)
- Stage 52. One spare turn or a legal reactive wall can pay for a two-step bypass. [Lean](52-two-step-bypass.lean) · [Check log](52-two-step-bypass.log) [52](52-two-step-bypass.md)
- Stage 53. Every Stage 49 obstruction with exactly two upper walls allows a two-step lateral bypass. [Independent geometry check](frontier-two-wall-geometry.json) [53](53-two-upper-wall-geometry.md)
- Stage 54. The prescribed Stage 49 policy reaches 98 entries where Stage 52 needs a stronger step, among 19,015 deduplicated B states. [54](54-two-wall-obstruction-audit.md)
- Stage 55. At both immediate sparse cuts, A wins by half-turn 29 or forces a third B wall by 28. If B opens with two upper walls, A forces a third upper wall or the same finish. [55](55-third-wall-forcing.md)

- Stage 56 handles the exact third roof wall H(h,8) at the gap-2 seed with B on d3 and A on g7. Twelve lower-wall decisions force a fourth B placement or a sprint win by half-turn 37. [56](56-third-roof-wall-race.md)

- Stage 57. A fifteen-entry policy handles pawn moves and waits while the upper graph and connected augmented layout survive. [57](57-third-roof-with-lower-waits.md)
- Stage 58. A verifies a replacement preparation after B guards f3–f2 with V(f,2). [58](58-protected-f-crossing-recovery.md)
- Stage 59. Of 81 legal first lower replies, 63 preserve the connected augmentation and 10 admit replacement tables under that condition. [59](59-first-lower-reply-coverage.md)
- Stage 60. Every one of the 81 legal first lower replies admits a checked preparation table with at most six remaining wall turns. [60](60-all-initial-lower-replies.md)

- Stage 61. For 25 first upper replies, a three-action preparation followed by a six-action sprint gives a conditional A win by half-turn 37. Six first upper replies fall outside the certificate. [61](61-upper-rank-preparation.md)

- Stage 62. All six first upper exceptions have checked preparations and sprints under reply-specific strip and augmentation conditions. The separate replay checks 11,915 sprint nodes. [62](62-occupancy-sprints.md)

- Stage 63. After H(a,8), all 583 first later lower walls during preparation have continuations. All 39 augmentation breaks have checked repairs. Remaining preparation conditions and the half-turn 39 deadline are stated in the theorem. [63](63-first-preparation-wall.md)

- Stage 64. After H(a,8), A wins by half-turn 39 against arbitrary legal B placements preserving rows 7–9. After H(f,2) and one exact B reply, every remaining preparation wall permits an immediate sprint if B walls. [64](64-all-lower-walls.md)

- Stage 65. For all 25 rank-six upper entries, A wins by half-turn 39 against arbitrary legal B walls preserving rows 7–9. Replay checks 1,934 exact lower walls after H(f,2) before the preparation branches into pawn moves or immediate sprints. [65](65-rank-six-preparation.md)

- Stage 66. All 84 first lower and pawn entries after H(b,2) admit an A win by half-turn 39 against every later wall preserving rows 7–9. Stages 64–66 now cover 110 of 115 replies under this condition. [66](66-rank-six-lower-entry.md)

- Stage 67. The five slow upper entries cover all 326 strip-preserving B wall replies to H(f,2) on half-turn 21. A has 110 replacement certificates for breaks of the original augmentation and wins by half-turn 49 under the selected continuation conditions. [67](67-slow-entry-first-lower.md)

- Stage 68. A four-wall west-aisle preparation gives a half-turn 43 deadline in all five slow entries when B waits to place walls until the sprint. Stages 67–68 cover the first lower wall at every preparation checkpoint, with 138 new repair certificates. Later walls must preserve the selected table's conditions. [68](68-west-aisle-preparation.md)

- Stage 69. A Lean-checked regional augmentation test permits ignoring pawn squares outside the nonterminal reachable region. Applied after V(h,2), it certifies every second lower reply to V(a,3) across the five slow entries with a half-turn 49 deadline and stated later conditions. [69](69-nonterminal-region.md)

- Stage 70. Recheck only the candidate placements reached by the remaining table after an actual lower deletion. This recovers 28 Stage 68 breaks (seven before the sprint), but none of 61 Stage 69 regional breaks. [70](70-local-suffix.md)

- Stage 71. In the five slow entries after H(f,2), V(h,2), V(a,3), H(h,3), an east-approach repair wins by half-turn 43 against every later strip-preserving wall. The replay checks 281 replies to H(h,1) and 8,838 sprint nodes. [71](71-east-approach.md)

- Stage 72. After V(h,2) on half-turn 22 in each of the five slow entries, V(a,3) and at most two more walls give A a win by half-turn 43 against every later strip-preserving reply. The replay checks 301 exact replies to V(a,3) and 111,904 sprint records. [72](72-all-second-lower.md)

- Stage 73. After the three B pawn replies to H(f,2) in each of the five slow entries, A wins by half-turn 43 against arbitrary later strip-preserving walls. The e3 reply permits half-turn 41. The replay checks 753,819 sprint records. [73](73-slow-entry-pawn.md)

- Stage 74. Splitting geometry from B's goal clock gives five shared sprint tables (4,711 nodes) for 40 more half-turn-22 wall replies, all won by half-turn 39 against arbitrary strip-preserving walls. The verified shortcut-distance lower bound is eight. [74](74-shared-roof-sprints.md)

- Stage 75. From the exact reachable d8/h4 state after B H(a,7) on half-turn 34, A wins within four pawn moves against every legal reply. If B closes the c8 exit, each edge of the detour becomes necessary for preserving A's route. The four-action bound is sharp for pawn-only A. [75](75-funneling-wall.md)

- Stage 80. After A plays d8 on half-turn 33, A wins after 99 of the 106 B replies. On 96 of them A repairs B's H(b,8) cut with H(a,7) and wins within nine half-turns. The seven unresolved replies are H(b,7), H(b,8), V(a,7), V(a,8), V(b,7), V(c,7), and V(c,8). [80](80-roof-wall-repair.md)

- Stage 81. All four Stage 80 pawn entries have exact A win rank nine. The H(b,8) entry admits a checked B defense through eleven half-turns. The eventual outcome after H(b,8) remains open. [81](81-roof-delay.md)

- Stage 82. After H(b,7), either V(c,7) or V(c,8) protects the c8 detour once H(b,8) arrives. A wins within nine half-turns. Together with Stage 80 this covers 100 of the 106 replies. [82](82-alternate-repair.md)

- Stage 79. The alternate west approach changes A's moves on half-turns 15 and 17 to d7 and c7. After A H(b,2) on 19, 108 of 115 B replies admit unconditional A wins by 29. The remaining replies are e3, H(b,7), H(b,8), H(c,7), V(a,7), V(a,8), and V(b,7). [79](79-west-approach.md)

- Stage 84. The capped full-rule search checked the six replies not covered by Stages 80/82. Legal prefixes replayed; outcomes remain unknown. It ruled out A wins only through 5–13 plies and B wins through 18 before hitting node/layout caps. [84-six-roof-obligations.md]

- Stage 83. The legal line Va7, c8, Hb8 blocks both the Ha7 repair and the proposed b8–a8 suffix. This rejects the fixed route, not the position outcome. [83](83-va7-c8-counterexample.md)

- Stage 79 audit. A separate replay checks all seven exceptions to the H(b,2) west-approach continuation. H(b,7)/H(c,7) cut c7–c8; e3 misses the sufficient race clock; H(b,8) and V(a–b,7–8) defeat the prescribed repairs. These reject only that policy; every game outcome remains open. [Audit](79-west-approach-independent-audit.md)

## Parallel results

- Bounded adaptive wall envelope: an independently checked pawn-only proof can group all wall placements that cannot change an inspected pawn edge during the horizon. The three-turn (7,7) fixture certifies A's six-half-turn win; one projected trace covers at least 173,058 concrete legal wall orders. The unresolved sparse and late frontier cases did not close. [Method and evidence](frontier-solver.md#bounded-adaptive-wall-envelope).

- Stage 75 closes one precise full-stock roof descendant: after H(a,7) on half-turn 34, A forces a win by half-turn 41 under all legal defenses, using only pawn moves at the entry with stocks (5,6). This is not a claim about all B replies on half-turn 34 or about the opening. [Funneling wall theorem](75-funneling-wall.md)

- Final-move wall footprint: exact search can leave all but at most four candidate wall slots implicit when the current pawn pair admits an immediate finish. The full certificate still expands them. At equal caps the e7/e2 full-stock position and its reflection ruled out A wins through eight half-turns instead of six; their outcomes remain open. [Method and replay](frontier-solver.md#final-move-wall-footprint).

- Packed last-wall search: Lean verifies the abstract recurrence. Independent replay verifies two seven-half-turn B wins from the Stage 44 late cuts with (A=1, B=0); the actual full-stock cases remain open. See [method and certificates](frontier-solver.md#packing-the-defenders-last-wall-into-one-exact-search).

- Optional cooperative reachability cutoff: under the same node and layout caps, three full-stock cases ruled out candidate wins two half-turns deeper. No new full-stock outcome was established. All emitted certificates passed the independent checker. The old cutoff remains the default. See [method and comparison](frontier-solver.md#optional-cooperative-pawn-reachability-cutoff).

- The distance-six sprint loses in one reachable layout. An extra preparation wall covers all 106 immediate replies with strip-preserving continuations. For 78 of those replies, the proof allows any one further strip-changing wall. Lean verifies the reachability argument for a compensating wall. [Preemptive wall and repair certificates](parallel-roof-preemptive-wall.md)
- Sartre compresses 124 wall replies to the early H(d,1) cut into 62 shared positions. The wall-first response V(e,1) leaves one pawn reply and 61 shared wall positions. [First pairing](parallel-early-opening-cut.md) · [Wall-first pairing](parallel-early-opening-cut-wall-first.md)

- Kepler verifies reachable live-cut positions with the same immediate cut geometry and opposite outcomes with zero or one A wall remaining. [Live-route cuts](parallel-live-cut.md)
- Wegener proves the middle-square capture criterion and verifies a live-reserve attack against its prescribed shortest route. [Middle-square capture](parallel-midline-pivot.md)
- The fixed-board distance invariant and termination bound have a Lean proof. [Lean source](parallel-distance-closure.lean) · [Assumptions](parallel-distance-closure.md) · [Verification log](parallel-distance-closure.log)

- The proof and log for the Stage 36 two-edge detour lemma are linked in the index, along with the Lean middle-square separator lemma and its log.

- Maxwell verifies that the later live-cut loss at H(d,2) survives both legal finishing endpoint guards for the specified prefixes. The lexicographic variant needs a small prefix repair. Alternative earlier B replies remain open. [Endpoint-guarded live-cut loss](parallel-guarded-live-cut.md)

- The frontier verifier independently proves the three sparse seeds with one B wall in 8, 10 and 10 half-turns after their cuts. The full-stock runs remain open at their caps. [Frontier evidence](frontier-solver.md)

- From the Stage 56 sprint entry with B below row 7 at ordinary distance at least six, a geometric corridor guarantees the original six-action sprint against any number of additions from 23 upper-wall placements. Eight placements can cut the protected edges. A separate adaptive policy handles one upper change drawn from 25 placements in up to seven A actions. [Sprint wall-turn accounting and corridor proof](parallel-roof-sprint-slack.md)

- Web-AI run status (Nov 27): Gen85 completed 64 rounds / 512 games / 1,024 optimizer updates and exported an EMA candidate. Its 1,200-ms first cohort failed (Pages 9, EMA 6, one unfinished); parity and replay-overlap passed, but no reserve cohort, browser responsiveness, or offline Barricade gate was run. Do not release or continue training on this evidence. See qudor-gen85-long-training-20261126/fresh-ema-first-cohort-result.md.

Related-work scope note: the 5×5 retrograde result and the 2026 generalized-board PSPACE-completeness proofs are catalogued in related-work-and-scope.md. Neither settles the fixed standard 9×9 opening.

- Separate quantization cohort (Nov 27): an earlier Gen85 model, not the freshly trained EMA, scored 7–9 versus Pages in 16 games and used p95 inference 1,157 ms; it failed the 1,200 ms qualification. Fresh EMA parity, replay-overlap, held-out, and response-time checks remain pending. Evidence: gen85-quantization-20261126/gen85-quantization-first-cohort.md.

General solver design: adaptive-wall-envelope-with-attacker-walls.md. It keeps a belief set of exact hidden defender-wall layouts and permits attacker walls only when legal across that set. This more general model remains design-only; the implemented restricted variant and its regression are recorded in adaptive-wall-envelope-attacker-regression.md.

- Separate 5-second search experiment (Nov 27): the older deep-trained MCTS candidate scored 5–7 in 12 games and used p95 inference 4,924 ms; it is not an equal-budget result and is disqualified under the 1,200 ms goal. It does not test the new EMA. Evidence: gen85-long-search-20261126/first-cohort.md.

- Fresh 64-round EMA gate (Nov 27): 1,200-ms first cohort failed, Pages 9 wins / EMA 6 / 1 unfinished; EMA inference p95 1,156 ms. Parity (66 states) and full replay-overlap (18,402 positions, no collisions) passed. No reserve cohort, GUI-browser or offline Barricade gate; do not release or train further on this evidence. Details: qudor-gen85-long-training-20261126/fresh-ema-first-cohort-result.md.

## Root obligations and recorded obstacles

A root win requires a policy for its contender and universal coverage of legal moves of the opposing player, followed by reaching the contender's goal in finite time. A root draw requires two safety policies, each independently covering all opposing moves from the opening.

Exact half-turn mirroring has concrete failure examples. Never placing walls fails for either player. Closing wall stocks and assuming all pawn-only layouts are decisive is refuted by Stage 13. A small-wall outcome cannot be promoted by giving the opponent new actions. A bounded search that reaches its cap leaves the unverified cases open. Existing draw certificates may be reused as absorbing exits when their exact state and inventories match.

Stage 26 requires an earlier change of policy on some noncentral wall histories. Stage 23 rules out a particular continued reflection after contact. Stage 24 demonstrates the importance of exact pawn timing and local wall choices under positive reserves. The safe continuation quantifier over the whole standard opening remains open. In the guard line, Stage 38 shows that early live-cut exits are unavoidable if B pairs neutral walls and answers pawn moves with pawn moves. The outcomes after those early exits remain open. Use the guarded live-cut loss as a test for any proposed continuation of Stage 34.

Under Stage 43 the B root proof needs a winning continuation at every first live cut of the new bounded frontier. Stage 55 covers both immediate sparse cuts through two B walls. Its conditional third-upper-wall result requires the first two B walls to affect the upper strip. The third upper wall, first lower walls before the second upper, the deeper e6/e3 gap-1 seed, and corrected exits still need full-stock analysis. The bounded solver caps leave the full-stock results open.

For the concrete Stage 56 roof state, Stages 60–62 assign conditional policies to all 112 legal B wall placements after H(b,2). Handle subsequent B placements that change the required sprint strip or invalidate the chosen preparation. The sprint after four exceptional vertical replies uses rows 6–9. Stages 64–66 discharge all further walls preserving rows 7–9 after 110 of the 115 replies to H(b,2), including augmentation breaks. After H(b,8) and V(c–f,7), Stages 67–68 cover the first lower reply regardless of preparation timing. The continuation still has obligations for later augmentation breaks, except after the 45 wall replies and 15 pawn replies covered by Stages 72–74. Of the 326 strip-preserving wall replies on half-turn 22, 281 still need augmentation-free continuations. Stages 80 and 82 cover 100 of 106 moves at the Stage 75 predecessor. Stage 84 checked the six remaining histories, but the full-rule search hit its caps; their outcomes and the predecessor remain open.

[Stage index](INDEX.md)




## Solver reduction (2026-11-27)

Lean checks an invariant-restricted lifting theorem: a fixed-board pawn-only win certificate transfers to full play once the opponent has zero walls, regardless of the contender's unused stock. This can serve as a search cutoff after the defender spends their last wall. It does not apply to the current six V(c,8) descendants, which begin with B=4. [Proof and exact assumptions](roof-zero-defender-stock-lift.md).

