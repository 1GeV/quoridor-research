# Standard Quoridor research

The objective is the perfect-play outcome of the fixed 9×9 empty opening, with A first and ten walls per side. Wall placements must preserve both routes. The game ends at the first goal arrival. Infinite play awards neither side a win. The standard root remains open.

[Continuation checkpoint](CHECKPOINT.md)

## Bounded exact solver

Either player can defend through the opponent's first 16 turns. The proof covers both move orders and every wall count. The resulting lower bounds for a forced win are 33 half-turns for the first player and 34 for the second. [Proof and scope](research-root-delay-16.md) · [Aggregate coverage](research-root-delay-16-complete-check.json)

The fourth-wall trap V(a,8) after A enters b8 is a full-rule B win with stocks (3,0). At two earlier positions A can play H(a,5) and force a seven-half-turn win. Lean checks the rank-reuse rule used to screen additional fourth-wall cases. [Trap and repairs](frontier-vb7-fourth-wall-trap.md) · [15-turn bound audit](research-root-astra-delay-15-audit.md).

From the standard opening either player can hold against the opponent's first fifteen turns with at most ten defending walls. The candidate reductions and exact replay cover 2,159,634 attacking wall sets in each move order, with 1,528,794,670 total search visits. The resulting worst-case lower bounds are 31 half-turns for A and 32 for B. Lean also verifies a shortest-route progress argument against a defender that stays on the goal row. [Opening proof and reproduction](research-root-delay-15.md) · [Back-row proof](back-row-shuttle.md)

Either side can defend the standard opening against the opponent's first 14 turns with at most eight walls. The proof enumerates compatible attacker wall sets, checks a two-row relaxation and replays the 24,629 retained sets in both move orders. A forced win, if present, has a worst-case lower bound of 29 half-turns for A and 30 for B. [Full proof and results](research-root-delay-14.md)

From the standard root, a single seven-wall defense holds through the attacking player's first 13 turns. The two-row relaxation leaves 1,375 attacker wall sets. Exact replay excludes each in both move orders over 1,239,688 states. The worst-case lower bounds are now 27 half-turns for an A win and 28 for a B win. [Proof and replay](research-root-delay-13.md)

At the exact c4/b4 contact after B's jump, a pawn-only A strategy wins with stocks (0,3). Independent streaming replay verifies 2,412,428 states and 7,402,527 transitions. The fourth B wall is still in scope for the actual stocks (3,4). [Proof and replay](slice-one-wall-bounds.md#three-defender-walls-after-the-jump-to-b4)

Lean now checks composition through verified win and safety exits of a fixed-layout slice. An outcome sandwich with one remaining wall classified some reduced-stock roots before evaluating every wall layout, but the c6 and c4 A wins against a remaining B wall required all layouts in this ordering. The actual c4/d4 contact position has a checked A policy over 83 of 84 B replies in 16 half-turns, using 12,240 route leaves. The single open reply is B:b4. Expanding the route projection to screen cuts with both players' route legality did not close it. [Slice experiment](slice-one-wall-bounds.md) · [Contact certificate](frontier-vb7-c4-contact-certificate.json)

Lean verifies unique-exit protection and monotonicity under a stronger wall-stock assignment with identical pieces, layout and turn. The V(b,5) response V(c,5) protects the transfer from c6 to c4 through 6,603 B reply pairs. Of the 3,306 c4 arrivals, 316 have a single checked fixed route. Two exact c4 samples have complete adaptive finishes. The c4 family, including the contact at d4, remains open. [Lean results and cut witnesses](wall-route-and-stock.md) · [Continuation results](frontier-vb7-c6-guarded-routes.md#follow-up-after-the-vb5-reply)

The Stage 84 V(b,7) branch has a checked c8 threat and a forced transfer to c6 after the sole delaying reply H(b,8). Full-rule replay groups 8,132 B reply pairs into 4,070 c6 states. At one reference c6 arrival, guarded routes and contact-aware repairs cover 93/94 B replies through half-turn 20 measured from that position. The remaining reply is V(b,5). [Funnel](frontier-vb7-c8-funnel.md) · [Guarded continuation](frontier-vb7-c6-guarded-routes.md)

[Full-rule first-live-cut solver and independent checks](frontier-solver.md)

After V(b,7) in Stage 84, a concrete defense blocks A through 19 half-turns across all 101 legal first actions. [Proof and replay](frontier-vb7-tempo.md)

The standard 9×9 rules and opening form a verified finite Lean arena. [Source](StandardQuoridorArena.lean) · [Verification log](StandardQuoridorArena.log)

## Conservative wall-enabled envelope experiment

The optional common-subgraph check permits attacker walls after hidden replies. A full-rule independent replay verifies its eight-half-turn win in a standard-reachable descendant with reserves (6,1). The six V(c,8) descendants remain open. [Proof and exact histories](robust-hidden-wall-standard-proof.md)

Lean verifies the hidden-edge-deletion pawn-tree lemma. The six-ply (7,7) fixture passes independent replay of all 12,461 projected states; a separate synthetic fixture also replays with one attacker-wall action. Neither decides the standard opening. Independent review supplies the lifting argument for the restricted model, which disables attacker walls after the first hidden defender-wall pass. On the six V(c,8) cut descendants, five horizon-17 searches capped; one found no A win within that bounded projected search. No full-game outcome changed. [Lean proof, regression audit, and artifacts](adaptive-wall-envelope-attacker-regression.md)

## Current disjoint roof branch

- For each of the two legal A pawn starts after V(c,7) and V(c,8), a checked legal B counterwall cuts the selected shortest route and raises A's static distance by four. The test refutes those four fixed shortest-route continuations only. In two concrete descendants, after B follows the listed pawn line and cuts the b-file route with H(a,8), A switches to c8 and forces a win within three half-turns against every reply (ranked certificates independently replayed). The broader roots remain open; for the six V(c,8)-branch wall cuts, adaptive pawn-only rank certificates are complete but four B walls remain. Full-rule searches still cap. The earlier repair-family filter is explicitly downgraded because it counted geometrically compatible and potentially illegal future attacks. [Counterwalls and exact lines](roof-vc78-adaptive-counterwall.md) · [Adaptive local win](roof-vc78-route-cut-adaptive-win.md) · [Certificate replay](roof-vc78-after-wall-cut-verification.json) · [Pawn-only continuation split](roof-vc78-pawn-only-continuation.md) · [Six first-wall cuts](roof-vc8-first-wall-cuts.json) · [Pawn-only responses after those cuts](roof-vc8-first-wall-pawn-audit.json) · [Adaptive pawn-only certificates](roof-vc8-first-wall-pawn-tablebase-verification.json) · [Pass-closed hidden-wall coverage](roof-vc8-hidden-wall-pass-closure.md)

## Parallel results

- The distance-six sprint loses in one reachable layout. An extra preparation wall covers all 106 immediate replies with strip-preserving continuations. For 78 of those replies, the proof allows any one further strip-changing wall. Lean verifies the reachability argument for a compensating wall. [Preemptive wall and repair certificates](parallel-roof-preemptive-wall.md)
- Sartre compresses 124 wall replies to the early H(d,1) cut into 62 shared positions. The wall-first response V(e,1) leaves one pawn reply and 61 shared wall positions. [First pairing](parallel-early-opening-cut.md) · [Wall-first pairing](parallel-early-opening-cut-wall-first.md)

- Kepler verifies reachable positions with the same immediate center-file cut and opposite full-rule outcomes, with zero versus one A wall remaining. [Live-route cuts](parallel-live-cut.md)
- Wegener gives a sufficient condition for taking the middle square and a live-reserve obstruction to its prescribed shortest route. [Middle-square capture](parallel-midline-pivot.md)
- The fixed-board distance invariant and termination bound have a Lean proof. [Lean source](parallel-distance-closure.lean) · [Assumptions](parallel-distance-closure.md) · [Verification log](parallel-distance-closure.log)

- Lean checks the two-edge reachability implication used by the Stage 36 detour proof. The grid placement and simultaneous guard selection remain in Stage 36. [Guard detours](parallel-guard-detours.lean) · [Verification log](parallel-guard-detours.log)
- Lean checks the distance separation that excludes jump contact along the middle-square escape. [Middle-square separator](parallel-midline-separator.lean) · [Verification log](parallel-midline-separator.log)

- Maxwell verifies that the later H(d,2) live-cut loss survives either legal second endpoint guard for the specified prefixes, including a repaired lexicographic pairing prefix. [Endpoint-guarded live-cut loss](parallel-guarded-live-cut.md)

- From the Stage 56 sprint entry with B below row 7 at ordinary distance at least six, a geometric corridor guarantees the original six-action sprint against any number of additions from 23 upper-wall placements. Eight placements can cut the protected edges. A separate adaptive policy handles one upper change drawn from 25 placements in up to seven A actions. [Sprint wall-turn accounting and corridor proof](parallel-roof-sprint-slack.md)

## Stage index

| Stage | Result | Remaining obligation |
| [253–256](255-vd4-hb7-cut-complete.md) | After V(b,6), both walls cutting c7–c8 confine A to {c6,c7} within rows 6–9. All 40 exact cut states in the H(d,5) line admit V(b,3) and a full-rule A win by 83. | Cover the remaining replies to c7. [Near-contact replay](255-vd4-hb7-near-policy-check.json) |
| [245–252](250-vd4-locked-western-entry.md) | After V(d,4) at half-turn 42, H(d,5) guarantees c6 on 55 or b6 on 57. When B has exhausted its walls, A wins by 69 from b5 and by 83 from c6. | Complete the positive-stock c6 and b6 layers. H(d,3) and H(d,4) still need an approach. [Sixth-rank replay](251-vd4-sixth-rank-entry-check.json) |
| [233–244](244-d5-wall-first-stock-transfer.md) | All four pawn replies and 82 wall replies at d5/g4 after half-turn 41 are A wins by 91. | Verify H(d,3), H(d,4), and V(d,4). |
| [227–232](232-d5-far-three-spend-complete.md) | All 222,734 far three-spend c5 arrivals win by 83. | Composed in Stage 243. |
| [224–226](226-d5-far-va7-composition.md) | Every legal far three-spend c5 arrival containing V(a,7) wins by 71. The V(b,5) subfamily has 213 exact certificates. | Composed in Stage 232. |
| [221–223](223-d5-far-guard-pair-coverage.md) | The compatible west guard pair closes 167,925 of 222,734 legal far three-spend positions by 81. | Resolve the complementary obstruction families. |
| [219–220](220-d5-two-spend-pawn-routing.md) | At h8/i7 with two early walls, 6,091 positions have a checked response to every B pawn move. All 18 exceptions have full-rule wins. | Cover the remaining wall replies. |
| [216–218](218-d5-i8-one-spend.md) | All 80 legal c5/i8 arrivals with one B wall spent are A wins by 77. | Used in the two-spend transfers. |
| [215](215-d5-c5-pawn-approach.md) | g3 is a full-rule A win by 91. The wider four-spend c5 layer wins by 77 for g3, g5 and h4. | Widen the live layers, starting with Stages 216–218. |
| [214](214-d5-early-wall-order.md) | At the half-turn-41 d5 predecessor, H(c,3), V(e,3), f4, and V(d,3) have full-rule A wins. There are 152 checked conditional wall orders. | Resolve further replies using the c5 approach or a bypass. |
| [209–213](213-ve3-frontier-composition.md) | From d5/g4 after H(c,3), A plays V(e,3) and wins by 91 against all 80 B replies. | Composed in Stage 214. |
| [206–208](208-ve3-early-wall-composition.md) | H(a,7), V(b,5), and V(b,6) are full-rule A wins by 83, 83, and 79. | Composed in Stage 213. |
| [205](205-ve3-one-spend-b6-transfers.md) | At all 3,502 unmatched one-spend direct b5 arrivals, A b6 is legal and every B pawn reply matches a checked child. | Handle the second B wall after b6 and the two- and three-spend entries. |
| [203–204](204-ve3-three-stock-direct-b5.md) | All twenty direct b5 arrivals with stocks (3,3) win by 75. A b6 covers all 1,591 replies through exact transfers, route policies, and the H(a,7) and contact repairs. | Extend the stock-transfer argument. |
| [201–202](202-ve3-pawn-first-he4.md) | A wins by 79 after all four initial pawn replies followed by e5, H(e,4). All wall spends and pawn replies on the detour are covered. | Finish the direct b5 arrivals. |
| [200](200-ve3-pawn-first-one-spend.md) | All 16 row-1 wall replies are A wins by 75. There are 30 full-rule wins among 80 immediate replies. Exact b5 transpositions cover 2,142 direct and 72 detour endpoints after an initial pawn reply and exactly one subsequent wall. | Cover the remaining direct endpoints and continue the wall-first layouts. |
| [199](199-ve3-ha7-and-west-wall-frontier.md) | Six west-wall replies are full-rule A wins, by half-turn 83 or earlier. | Repair the live direct branches of H(a,7), V(b,5), and V(b,6). |
| [198](198-ve3-two-entrance-finishes.md) | H(a,1), H(a,8), and V(a,7) close through both b5 entrances by 75, 83, and 71. Nine of 80 immediate replies are full-rule A wins in this batch and the prior stages. | Expand the checked wall-reply range. |
| [196–197](197-ve3-adaptive-b5-frontier.md) | Six of 80 immediate replies to V(e,3) are full-rule A wins. An adaptive switch after H(e,4) forces b5 by 63 through all 74 open first replies. | Transfer the b5 finishes across the remaining wall layouts and stocks. |
| [195](195-ve3-hf4-continuation.md) | Every continuation after immediate H(f,4) at the V(e,3) frontier loses to A by 75. The one-wall layer uses 1,292 exact transfers. | Composed with Stages 196–197. |
| [193–194](194-ve3-route-frontier.md) | The V(e,3) predecessor has 80 B replies. Exact replay covers 75 delayed V(d,4) transpositions. Five immediate wall replies admit a protected b5 arrival by 59 and a win by 73 if B has no walls left after 60. | Stage 195 closes H(f,4). Four other live-stock b5 continuations remain. |
| [186–192](192-d6-d5-east-composition.md) | Full-rule win by 91 after H(c,3), V(e,3), V(d,4) at d5/g4. All 77 legal replies to A:d6 are covered. | Cover alternatives to immediate V(d,4) after V(e,3). |
| [185](185-d6-e5-entry-region.md) | Uniform e5 win for 30 B squares, allowing up to two prior added walls. | Composed in Stage 192. |
| [183–184](184-d6-f5-contact-composition.md) | Full e5/f5 win by half-turn 91. | Cover other e5 entries and push back to the H(c,3) branch. |
| [180–182](182-d6-contact-exit-continuations.md) | b4 is forced from e5/f5. The spent-two cases and most live-stock b5 arrivals have finishing certificates. | Cover the b6/b5 contact and the three remaining one-wall pawn destinations. |
| [179](179-d6-contact-corridor.md) | A can force a b4/b5/c4 arrival by 61 from e5/f5 along the degree-two corridor, including pawn contact. | Certify the exit frontier. |
| [178](178-d6-hc3-corridor-composition.md) | Full-rule A win by 79 from e5/g4 with reserves (3,2). | Lift to the other e5 arrivals and earlier east-side moves. |
| [176](176-d6-hc3-b5-corridor.md) | A reaches b5 by 63 from the H(c,3) e5/g4 descendant and wins by 77 if both B walls are spent by 64. | Continue the live-stock b5 arrivals. |
| [174](174-d6-d5-first-seam.md) | A d5 before V(d,3) yields a checked c5 approach through 85 of 89 replies. | Resolve the four blockers and the continuation envelopes. |
| [173](173-seam-first-pawn-rotation.md) | Lean verifies the route conditions for rotating B's first ordinary move ahead of a wall block. On the early seam, f4 after up to four walls gives a Stage 156 win. | Cover different pawn steps and blocked approaches. |
| [172](172-d6-commutation-seam.md) | d6 history transfers cover 7,351 delayed f4 cases. The preemptive seam reaches c5 after 82 of 84 replies. | Cover the alternative replies and seam arrivals. |
| [170](170-d5-composition.md) | A wins at d5/f4 against all 95 replies by half-turn 91. | Lift to d6/g4 after half-turn 39. |
| [169](169-d5-adaptive-residual.md) | H(b,3) and V(a,7) policies close all sixteen remaining wall pairs. | Composed in Stage 170. |
| [168](168-d5-exact-residual.md) | Exact replay certifies both c5 double cuts and 76 other layouts. Coverage is 3,874 of 3,890. | Resolve 16 residual layouts. |
| [167](167-d5-four-major-references.md) | Five continuations for the four major wall families add 314 wins. Coverage is 3,796 of 3,890. | Check the 94 exact residual layouts. |
| [166](166-d5-more-reference-walls.md) | Six more b5 references add 423 wins, covering 3,482 of 3,890 two-wall layouts. | The 408 remaining pairs concentrate on H(a,7), H(b,8), V(b,6), and H(d,5). |
| [165](165-d5-c6-wall-transfer.md) | Two c6 reference policies add 149 wins and bring coverage to 3,059 of 3,890 layouts. | 831 pairs remain, including 22 with V(b,4) or V(b,5). |
| [164](164-d5-reference-wall-transfer.md) | Tracking one early B wall in the reference adds 443 wins. The total is 2,910 of 3,890 layouts. | The 980 remaining pairs include the cuts of c5–b5. |
| [163](163-d5-hidden-pair-transfer.md) | A shared b5 continuation proves 2,467 of 3,890 two-wall layouts by half-turn 61. | Verify the 1,423 remaining layouts after two wall replies. |
| [162](162-d5-va7-first-win.md) | A wins by half-turn 91 after B V(a,7) at d5. Replay covers all 89 replies to c5. | Another 89 first wall replies at d5 remain. |
| [161](161-d5-delayed-seam.md) | All 85 delayed V(c,4) cuts after c5 are wins by half-turn 91. The four blocked V(d,3) repairs use b5 and win by 61. | Classify 7,780 ordered two-wall histories with another second wall. |
| [160](160-d5-wall-pawn-transposition.md) | All 352 wall–pawn sequences after d5 and c5 transfer to the pawn-first certificates and win by half-turn 61. | Classify 7,865 ordered two-wall sequences. |
| [159](159-d5-pawn-menu-complete.md) | A wins by half-turn 61 after any of the four B pawn replies at d5. V(b,4) and V(b,5) after c5 are now covered. | Ninety wall replies at d5 remain after the Stage 156 seam win. |
| [158](158-d5-b5-common-routes.md) | The b5 policy closes another 84 observations after c5. Stages 157–158 cover 90 of 92 by half-turn 61. | Cover V(b,4) and V(b,5). |
| [157](157-d5-pawn-reply-continuations.md) | After d5, B f3/f5/g4, A c5, six observations have full-rule winning continuations by half-turn 61. | Cover the other first-wall observations and the earlier wall replies at d5. |
| [156](156-seam-full-coverage.md) | After the exact V(c,4) seam cut, A forces a win by half-turn 91 against all legal B actions. | Classify the other 94 replies at the preceding d5 position. |
| [155](155-seam-vb5-illegal-ha8.md) | All 2,829 projected three-wall V(b,5) layouts are covered by half-turn 87. | Compose with the other wall counts at the seam. |
| [154](154-seam-joint-cut-transfer.md) | The joint V(b,4) and H(c,5) cut forces c4. The transposed pawn reply and eight reference boards settle every corresponding three-wall arrival by half-turn 87. | Only V(b,5) with illegal H(a,8) remains to classify. |
| [153](153-seam-vb5-ha8-transfer.md) | All three-early-wall V(b,5) arrivals with legal H(a,8) are A wins by half-turn 77. | Handle V(b,5) when H(a,8) is illegal and the joint V(b,4)/H(c,5) cut. |
| [152](152-seam-three-wall-transposition.md) | The three-early-wall histories with b5 open, or with V(b,4) and c6 open, are A wins by half-turn 91. | V(b,5) or the joint V(b,4)/H(c,5) cut require additional policies. |
| [151](151-seam-last-wall-transfer.md) | With three early B walls, a legal b5 or c6 start wins by half-turn 81 if B spends its last wall in reply. | Account for the B pawn reply retaining a wall and the layouts where both starts are blocked. |
| [150](150-seam-four-early-walls.md) | Every V(c,8) seam history with four early B walls has a full-rule A win by half-turn 77. The certificate uses 51 reference nodes and three bounded pawn leaves. | Three early B walls remain, including the last wall B can spend after the approach. |
| [149](149-seam-early-wall-cores.md) | With three or four early B walls, five required wall pairs guarantee a pawn-only A win by half-turn 73. The checker handles arbitrary additional early walls in 28 reference cases. | Extend the same coverage to other early-wall families. |
| [148](148-seam-two-wall-complete.md) | The final two triples have protected routes by half-turn 67. All 3,139 projected two-early-wall layouts are covered by half-turn 91. | Cover three and four early B walls on the seam approach and earlier alternatives. |
| [147](147-seam-b5-route-menu.md) | Sixteen short route plans close 961 more triples by half-turn 71, completing 482 parent pairs. | Two triples across five parent pairs remain. Coverage is 3,134 of 3,139 layouts. |
| [146](146-seam-ha7-complete.md) | The final three H(a,7) triples have full-rule wins and exact witness histories. All 426 H(a,7) obligations from Stage 122 are resolved. | The b5 approach has 963 other triples across 487 pairs. |
| [145](145-seam-ha7-contact-repairs.md) | Adaptive use of H(c,5) and the b6 bypass proves another 282 H(a,7) triples by half-turn 81. | 2,652 of 3,139 layouts are covered. Three H(a,7) triples and 963 others remain. |
| [144](144-seam-ha7-triples.md) | The guard transfer resolves 71 more H(a,7) triples, including one excluded by goal legality. | Coverage is 2,506 of 3,139 layouts. The other 285 H(a,7) triples require a new guard or pawn continuation. |
| [143](143-seam-ha7-vb6-transfer.md) | In the V(c,8) seam, the V(b,8) guard closes 70 previously open triples containing V(b,6) and H(a,7). A wins by half-turn 81. | Coverage is 2,442 of 3,139 two-wall layouts. The triple with V(b,8) already placed remains. |
| [142](142-vc7-c4-c3-continuations.md) | All three pawn replies and five wall replies at the c4/c3 west arrival have A win certificates by half-turn 73. | 76 first wall replies remain at this arrival. |
| [141](141-vc7-c6-c5-complete.md) | The c6/c5 contact at half-turn 57 is a full-rule A win by half-turn 73 across all 85 B replies. | Lift to the other replies at the c4/c3 west arrival. |
| [140](140-vc7-c6-c5-frontier.md) | From c6/c5 after the V(c,7) west crossing, A wins after 81 of 85 B replies by half-turn 73. | H(b,7), H(b,8), V(b,6), and V(b,7) remain. |
| [139](139-vc7-c8-contact.md) | From c6/c7 after the V(c,7) west crossing, A forces a win by half-turn 71. H(b,8) is handled by b8 and one repair against V(a,8). | Cover the other replies after the c4/c5 contact and the other western arrivals. |
| [138](138-vc7-west-c4-east-family.md) | Four western arrivals at c4 with B still east are full-rule wins by half-turn 75. | Six pawn-only approach arrivals and earlier wall replies remain. |
| [137](137-vc7-west-c4-d5-win.md) | From the exact c4/d5 arrival with B to move, A wins by half-turn 75 against all 80 first replies. | Prove wins from the other western arrivals. |
| [136](136-vc7-vc2-crossings-complete.md) | A crosses west from all 80 V(c,2) obstructions. The two hardest crossings take at most fifteen and nineteen A turns. | Verify winning continuations from the western arrivals. |
| [135](135-vc7-vc2-reroute.md) | After the V(c,2) cut at d3, 78 of 80 exact positions allow a forced west crossing within four A actions. | Cover H(c,3) and H(d,3), then verify finishes from western arrivals. |
| [134](134-vc7-crossing-obstructions.md) | Classifies all immediate west-crossing obstructions after the V(d,5) approach. The unique d4 wall triple leads to the Stage 133 win. | Handle V(c,2) at d3 and prove finishes from the western arrivals. |
| [133](133-vc7-vc5-blocking-history-win.md) | The exact Stage 132 blocking history ends in an A win by half-turn 93. A exits through e4 and the d3 crossing. | Extend this or another exit policy to the rest of the V(c,5) frontier. |
| [132](132-vc7-d6-lower-fork.md) | V(d,5) forces d5 and then d4, d3 or c4 against all replies after V(c,5). A legal wall sequence prevents a guaranteed west crossing within three pawn moves. | Establish an adaptive exit or change the first move. |
| [131](131-vc7-d6-six-repairs.md) | The six adaptive repairs cover 92 of 93 first replies at d6. A wins by half-turn 65 in each covered branch. | Resolve V(c,5), the only remaining reply. |
| [130](130-vc7-d6-partial.md) | At d6/c4 in the V(c,7) history, A wins after 86 of 93 B replies by half-turn 65. | Resolve the two pawn replies and five wall replies, including the immediate V(c,5) cut. |
| [129](129-vc7-c6-complete.md) | From c6/b4 after half-turn 49 in the V(c,7) history, A wins by 65. The checker covers all 92 first replies with 7,632 route certificates. | Lift to the preceding d6 position. |
| [128](128-vc7-b6-complete.md) | H(b,5) and V(a,7) close all 93 legal B replies at the V(c,7) b6 position. A wins by half-turn 65. | Lift to the preceding exact c6 position. |
| [127](127-vc7-b6-transfer.md) | An adaptive b7 continuation covers 90 of 93 replies one turn earlier than Stage 89 in the V(c,7) history. | Repair c5, H(a,7) and V(b,6). |
| [126](126-seam-c6-complete.md) | Exact corridor policies close both remaining c6 wall triples. All 75 layouts using c6 are wins by half-turn 91. | The 764 uncovered two-wall layouts all use b5. |
| [125](125-seam-c6-extra-wall-repairs.md) | Seventeen further groups close 72 of the 75 layouts using c6. Across all families, 2,372 of 3,139 projected two-wall layouts have full-rule wins. | Resolve both triples with V(b,4), V(b,6), and H(b,7) or H(c,7). |
| [124](124-seam-c6-hidden-wall-transfer.md) | The order of the other two walls at c6 can be chosen to reuse a reference continuation. This closes 66 layouts. | Repair nineteen remaining third-wall groups. |
| [123](123-seam-ha8-two-wall-win.md) | All 73 layouts assigned H(a,8) have full-rule wins. The checker covers 5,141 immediate wall observations with 340 alternate route plans. | The b5 family has 764 open layouts and the c6 family has 75. |
| [122](122-seam-three-wall-transpositions.md) | Grouping by the three placed walls leaves 1,389 distinct third-wall obligations in the b5 family. | Certify the remaining groups and discharge their parent pairs. |
| [121](121-seam-local-alternate-routes.md) | Bounded alternate routes add twelve full-rule wins, bringing the projected two-wall total to 2,227 of 3,139. | Reuse proofs across third-wall positions with the same wall layout and pawn squares. |
| [120](120-seam-exact-leaf-transfer.md) | Exact goal checks and reuse of an already installed wall increase full-rule coverage to 2,215 of 3,139 projected two-wall layouts. | Repair 776 b5 layouts and cover the 148 layouts starting c6 or H(a,8). |
| [119](119-seam-pocket-transfer.md) | Branch-specific tests and a four-square detour proof for V(b,8) close 1,333 two-wall layouts by half-turn 79. | Relax the leaf witness tests and handle the other starts. |
| [118](118-seam-hidden-wall-family.md) | A protected reference policy handles all immediate third walls in 470 projected two-wall layouts. | Use branch-specific protections to increase coverage. |
| [117](117-seam-four-two-wall-wins.md) | All four exceptions to the two-wall scheduling transfer now have unrestricted wins by half-turn 87. The check includes 287 immediate third-wall observations. | Cover immediate third walls in the larger transfer families. |
| [116](116-seam-d3-full-win.md) | A wins the remaining c4/d3 contact by half-turn 87 against full future play. Together with the transfers, this covers every immediate B pawn reply across the 3,139 projected two-wall layouts. | Cover the immediate third B wall in the conditional branches. |
| [115](115-seam-d3-lower-crossing.md) | From the remaining c4/d3 pawn-contact case, A forces b7 or a win in eleven half-turns. The checker covers 324 exact replies on the jump exchange. | Prove finishes from the b7 arrivals. |
| [114](114-seam-two-wall-pawn-repairs.md) | Three repairs close the remaining pawn replies in three more layouts. Of 3,139 projected two-wall layouts, 3,138 now have complete pawn-reply coverage. | Resolve c4/d3 after H(c,5) and V(b,4), and account for immediate wall replies. |
| [113](113-seam-two-wall-pawn-transfer.md) | Reordering the second early B wall and the first pawn reply to the exit strategy transfers the one-wall policies to 3,135 of 3,139 projected two-wall layouts. | Close the four exceptional wall pairs and the immediate wall replies. |
| [112](112-seam-vb6-final-one-wall.md) | The V(b,6) repair closes the last one-wall layout. All legal seam arrivals with at most one early B wall win by half-turn 79. | Cover the remaining arrivals with two or more early B walls. |
| [111](111-seam-vb4-win.md) | With V(b,4) the only early wall, A c6 wins by half-turn 71. The certificate verifies 6,122 second-reply observations. Coverage is 81 of 82 one-wall layouts. | Close the early V(b,6) layout. |
| [110](110-seam-vb5-west-detour.md) | With V(b,5) the only early wall, A H(a,8) wins by half-turn 77. The H(c,5) cut admits H(b,7) and an adaptive detour. Coverage is 80 of 82 layouts. | Close V(b,4) and V(b,6). |
| [109](109-seam-hd5-contact-repair.md) | With H(d,5) the only early B wall, A wins by half-turn 77. H(c,3) handles two contact cases after the setup V(b,8). Coverage is 79 of 82. | Close V(b,4), V(b,5), and V(b,6). |
| [108](108-seam-three-one-wall-repairs.md) | After b5 and H(a,7), three checked repairs close H(d,7), V(d,6), and V(d,5) as the only early B wall. Coverage is 78 of 82 layouts. | Close H(d,5), V(b,4), V(b,5), and V(b,6). |
| [107](107-seam-one-wall-transfer.md) | For exactly one early B wall, 75 of 82 projected layouts are certified wins by half-turn 79. The replay checks 6,197 first replies after b5. | V(b,4) and V(b,5) close b5. Five other layouts need a continuation against H(a,7) after b5. |
| [106](106-seam-pawn-approach-win.md) | If B spends no walls in the six seam approach turns, A starts with b5 from any of 19 projected endpoints and wins by half-turn 71 against full future play. | Cover arrivals with earlier B walls outside the guard families. |
| [105](105-seam-two-wall-guard-classification.md) | Every two-wall seam arrival with at least one west roof guard is a win by half-turn 79. Eight blockers of the missing guard admit direct alternatives. | Cover arrivals with no guard and multiwall interference with those alternatives. |
| [104](104-seam-complete-one-guard.md) | At the seam with one guard and a legal placement of the other, A completes the pair on half-turn 55 and wins by half-turn 79. An adaptive pawn-contact policy covers 426 legal replies. | Cover missing guards and illegal completions. |
| [103](103-seam-guarded-continuation.md) | When both west roof guards are present after half-turn 54, A wins by half-turn 77 against all subsequent legal replies. The check includes arbitrary extra approach walls. | Cover the cases with fewer roof guards. |
| [102](102-seam-west-roof-win.md) | When B uses the five approach turns to place H(a,7), H(b,8) and make three pawn moves, all 820 projected first replies to c5 are covered within sixteen half-turns. | Stage 103 extends the quantifier to extra approach walls. |
| [101](101-seam-exit-clock.md) | After the forced seam arrival, B requires at least 11+w B turns if A remains on b/c in rows 5–8, where w is the number of prior B wall turns during the approach. | Build a winning continuation for the possible arrival layouts. |
| [100](100-d5-seam-transfer.md) | After V(c,4), A V(d,3) forces arrival at c5 in eleven half-turns against all legal B replies. | Prove a finish from the possible c5 layouts and keep covering the other d5 replies. |
| [99](99-d5-seam.md) | V(c,4) alone blocks the c5 move at d5. Two edges of the row-3 approach are protected by either pawn remaining on the east side. | H(c,3), H(d,3), and H(c,5) can cut other approach edges. The d5 frontier remains open. |
| [98](98-c5-complete.md) | All 95 replies to c5 at half-turn 43 in the V(c,8) history are covered. A wins by half-turn 61. | Lift through B replies after d5. |
| [95–96](96-c5-coverage.md) | A wins after 93/95 B replies at c5 in the V(c,8) history. The checked bound is seventeen half-turns after a covered reply. | V(b,4) and V(b,5) close c5–b5 and still need continuations. |
| [94](94-b5-complete.md) | All 95 replies to b5 are covered in the V(c,8) history. A wins by half-turn 61. | Lift through B replies after c5. |
| [93](93-b6-complete.md) | All 95 replies in the exact V(c,8) b6 position are covered. A wins within 16 half-turns from B to move. | Move coverage back through the preceding b5 turn. |
| [92](92-b6-wall-pair-repair.md) | Contact-aware checks and a repair for the H(a,8)/H(d,7) wall pair bring the V(c,8) b6 frontier to 93/95. | H(a,7) and V(b,6) lead to the same unresolved b7 state under the current policy. |
| [90](90-b6-b7-policy-transfer.md) | Transfer of the b7 policy and extra repairs cover 90/95 B replies one turn earlier at b6 in the V(c,8) history. The V(c,7) check covers 6/93. | Close the five remaining V(c,8) replies, then address the less robust V(c,7) transfer. |
| [89](89-b7-full-frontier.md) | Both exact b7 positions are full-rule A wins. All 92 and 94 B replies are covered within 16 and 10 half-turns, respectively. | Lift through earlier B choices at b6 and beyond. |
| [88](88-b7-seven-ply-repairs.md) | Seven further exact seven-half-turn wins. The two b7 positions have certified responses to 90/92 and 93/94 B replies. | H(a,7) in both histories and H(a,8) in the V(c,7) history require longer or adaptive policies. |
| [87](87-b7-wall-repairs.md) | V(a,7) gives exact five-half-turn wins after V(b,7) and V(b,8) in both b7 histories. H(c,7) also works once. | At each of the five remaining replies B can prevent a five-half-turn A win. Longer continuations remain open. |
| [86](86-b7-fork.md) | Checked b8 fork wins within five half-turns after 85/92 and 87/94 B replies to b7 in two exact V(c,7)/V(c,8) histories. | The same seven B walls prevent that b8 start or its deadline in each history. Find alternate moves or a longer policy. |
| [85](85-compositional-wall-masks.md) | Lean and replay verify repeated defender-wall masking for six V(c,8) descendants with stocks (4,4). The first B turn has 4–18 wall replies outside the applicable mask. | Cover walls outside the current suffix mask and lift through earlier replies. |
| [83](83-va7-c8-counterexample.md) | Exact replay refutes the Ha7 repair and fixed detour after Va7, Hb8. | Other A continuations remain open. |
| [84](84-six-roof-obligations.md) | Six residual replies were replayed; bounded full-rule searches hit caps with outcomes unknown. | Resolve any local position or change the preceding A move. |
| [82](82-alternate-repair.md) | Two different walls repair the c8 detour after H(b,7). | Six of the 106 predecessor moves remain open. |
| [81](81-roof-delay.md) | Four Stage 80 wins have exact rank nine. An immediate H(b,8) delays A beyond eleven half-turns. | The H(b,8) outcome remains open. |
| [80](80-roof-wall-repair.md) | Reactive H(a,7) repair certifies 99 of the 106 B replies after d8. | Seven replies remain open. |
| [79](79-west-approach.md) | On the west approach after A H(b,2), entering c8 before the repair yields unrestricted wins for 108 of 115 B replies, by half-turn 29. | The other seven replies defeat this continuation only; separate route-policy counterexamples are replayed, but their game outcomes remain open. |
| [75](75-funneling-wall.md) | A wins a reachable third-roof recovery against every legal B reply, within four pawn moves. The last three edges become protected by route legality. | Certify the parent and other strip-changing wall branches. |
| [74](74-shared-roof-sprints.md) | Five shared geometry tables and a separate race clock cover 40 more lower replies by half-turn 39. | 281 other half-turn-22 strip-preserving wall replies still need removal of the augmentation premise. |
| [73](73-slow-entry-pawn.md) | All pawn replies to H(f,2) in the five slow entries admit wins against arbitrary later strip-preserving walls by half-turn 43, or 41 after e3. | Handle other half-turn 22 wall replies and strip changes. |
| [72](72-all-second-lower.md) | After V(h,2) on half-turn 22, A wins by half-turn 43 in the five slow entries against arbitrary later strip-preserving walls. | Cover the other half-turn 22 replies and later strip changes. |
| [71](71-east-approach.md) | After the exact second lower reply H(h,3), A wins by half-turn 43 in all five slow entries against arbitrary later strip-preserving walls. | Cover different second lower replies and strip changes. |
| [70](70-local-suffix.md) | Reachable-node legality reuses the original preparation suffix in 28 of 138 Stage 68 augmentation breaks; seven still require preparation. | A later failed suffix check still needs a continuation. |
| [69](69-nonterminal-region.md) | A Lean-checked regional route test covers unused nonterminal components. After V(h,2), A handles all 286 second lower wall replies to V(a,3) across the five slow entries. | Cover other second lower walls and subsequent augmentation breaks. |
| [68](68-west-aisle-preparation.md) | Four walls suffice in the five slow entries without a B preparation placement. A handles the first strip-preserving B wall at every preparation checkpoint. | Cover later augmentation breaks and strip changes. |
| [67](67-slow-entry-first-lower.md) | In all five slower upper entries, A handles each first additional lower reply with a checked continuation and a deadline of half-turn 49. | Later augmentation breaks and changes of the required strip remain. |
| [66](66-rank-six-lower-entry.md) | All 81 first lower placements and three pawn replies admit a win by half-turn 39 against arbitrary strip-preserving B walls. | Later upper attacks and five exceptional first upper replies require further continuations. |
| [65](65-rank-six-preparation.md) | All 25 rank-six first upper replies admit an A win by half-turn 39 against arbitrary strip-preserving B placements. | Cover later upper attacks and extend to the other five first upper replies. |
| [64](64-all-lower-walls.md) | After H(a,8), A wins by half-turn 39 against all strip-preserving B placements. | Cover later upper attacks and extend the preparation method to other entries. |
| [63](63-first-preparation-wall.md) | After H(a,8), all 583 first later lower replies during preparation have continuations. 39 require repair. | Cover a later wall that invalidates the selected table and upper changes during preparation. |
| [62](62-occupancy-sprints.md) | All six remaining first upper placements have conditional preparation and occupancy-dependent sprint certificates. | Cover later strip changes and broken preparations. |
| [61](61-upper-rank-preparation.md) | 25 first upper replies admit a three-wall preparation and a uniform six-action sprint. | Cover six exceptional replies and later walls that break the stated premises. |
| [60](60-all-initial-lower-replies.md) | Every one of the 81 legal first lower replies admits a checked preparation table with at most six remaining wall turns. | Handle upper replies and later placements invalidating the chosen augmented layout. |
| [59](59-first-lower-reply-coverage.md) | Of 81 legal first lower replies, 63 preserve the connected augmentation and 10 admit replacement tables under that condition. | Stage 60 covers the eight remaining replies. |
| [58](58-protected-f-crossing-recovery.md) | A verifies a replacement preparation after B guards f3–f2 with V(f,2). | Later B walls can invalidate the replacement candidate set. |
| [57](57-third-roof-with-lower-waits.md) | A fifteen-entry policy handles pawn moves and waits while the upper graph and connected augmented layout survive. | Some B walls invalidate the candidate set. |
| [56](56-third-roof-wall-race.md) | After the concrete third upper wall H(h,8), a lower-wall preparation forces a fourth B wall or A victory by half-turn 37. The sprint handles pawn contact. | Cover further B placements during the preparation and other third upper walls. |
| [55](55-third-wall-forcing.md) | At both immediate sparse cuts, A wins by half-turn 29 or forces a third B wall by 28. If B opens with two upper walls, A forces a third upper wall or the same finish. | Handle the third upper wall under full stocks and extend to the deeper gap-1 cut. |
| [54](54-two-wall-obstruction-audit.md) | The prescribed Stage 49 policy reaches 98 entries where Stage 52 needs a stronger step, among 19,015 deduplicated B states. | Stage 55 handles all 98 entries. |
| [53](53-two-upper-wall-geometry.md) | Every Stage 49 obstruction with exactly two upper walls allows a two-step lateral bypass. [Independent geometry check](frontier-two-wall-geometry.json) | Compare the race clocks before choosing the two-step route. |
| [52](52-two-step-bypass.md) | One spare turn or a legal reactive wall can pay for a two-step bypass. [Lean](52-two-step-bypass.lean) · [Check log](52-two-step-bypass.log) | Check the hypotheses at each obstruction. |
| [51](51-deeper-gap1-two-upper-walls.md) | The additional e6/e3 gap-1 seed forces a second upper wall by half-turn 22 or an A win by half-turn 23. | The independent one-wall certificate finishes within ten half-turns of the cut. |
| [50](50-second-wall-recovery.md) | Both sparse immediate cuts force two upper walls or an A win by half-turn 21. One exact two-wall obstruction requires a third upper wall or loses by half-turn 25. | Other second-wall obstructions and full-stock outcomes remain. |
| [49](49-full-stock-sidestep.md) | A can resume the upper sprint after any wall that leaves an adjacent file with an open straight route. The first obstruction needs two upper walls. | Cover obstructions where no one-step bypass survives. |
| [48](48-fast-exit-classification.md) | Every uncorrected fast on-file exit with an open A sprint has no earlier walls. There are three exact exit geometries up to reflection. | Solve the three full-stock cases and cover exits outside the hypotheses. |
| [47](47-sparse-low-cut-second-wall.md) | At either sparse immediate cut A forces a second B wall or wins by half-turn 23, including the gap-2 jump check. | Stage 49 tracks relevant upper walls under full stocks. |
| [46](46-sparse-gap1-second-wall.md) | A defeats all continuations with at most one B wall at the sparse e7/e2 gap-1 cut. | Stage 47 extends to the sparse gap-2 cut. |
| [45](45-late-cut-tempo-and-upper-reply.md) | A tempo bound limits earlier A walls ahead of a fast uncorrected cut. B has a legal upper attack against the prescribed sprint. | Stage 48 classifies fast on-file prefixes and Stage 49 permits route changes. |
| [44](44-first-live-cut-frontier.md) | Under Stage 43 every first live cut is by half-turn 15 without correction or 17 with it. The sharp maximum A wall counts are eight and five. [Geometry and sharp histories](44-live-cut-frontier-check.json) | Cover all live-cut continuations with the actual reserves. |
| [43](43-rear-wall-timing-correction.md) | A route-legal rear wall replaces the neutral wait. B spends at most one wall and wins by half-turn 36 if A makes no live cut. | Stage 44 bounds the new exit set. |
| [42](42-timing-correction-transposition.md) | Neutral preparation can be transposed into the timing correction if the wall rule ignores the on-file pawn positions. The lexicographic rule loses by half-turn 29. [Full-state check](42-transposition-check.json) | Use position-dependent replies or remove the neutral wait. |
| [41](41-advance-on-wall-turns.md) | Advancing on early wall turns with one timing correction and paired waits wins by half-turn 36 on every history without an A live cut. [Pawn audit](41-timing-correction-audit.json) | Cover first live cuts and the losses reached during the waits. |
| [40](40-route-illegal-upper-cut.md) | Against Stage 39 followed by lexicographic pairing, A forces a win with either endpoint guard. The remaining compatible upper cut fails the route rule. | Alternative B replies before the live cut are open. |
| [39](39-upper-run-denial.md) | After the first three A walls in Maxwell's witness, B can retain its endpoint guard and keep an upper attack geometrically compatible against all further neutral walls. | Stage 40 shows why geometric compatibility alone fails. |
| [38](38-forced-low-live-cut.md) | A can force a legal first live cut at gap 1 or 2 by half-turn 9 against any neutral pairing and pawn replies. | Establish full-rule continuations on these early exits or change the pairing prefix. |
| [37](37-sharp-route-legal-guard-spacing.md) | Every set of gaps spaced at least three apart has a component-preserving paired guard policy at arbitrary pawn positions. This includes all three-gap sets. | Cover live cuts before protection and at other gaps. |
| [36](36-off-file-separated-guards.md) | Component-preserving replies guard multiple gaps with arbitrary pawn positions. This covers separation at least four and interior pairs at distance three. | Stage 37 covers the remaining spacing-three pairs and triples. |
| [35](35-any-single-gap.md) | Two paired replies can guard any one prespecified e-file gap. Independently verified for every eligible A cell, including earlier cuts elsewhere. | A can still cut other gaps or attack before the guard is installed. |
| [34](34-endpoint-guard-race.md) | The guarded center race still wins by half-turn 36 if A preserves B’s remaining route. Two paired wall replies permanently guard e1–e2. | Cover remaining live-route cuts. |
| [33](33-separated-guard-theorem.md) | Gap spacing of at least three exactly characterizes which sets can all be guarded in the neutral paired-wall game. The positive replies are legal with both pawns on e. | Extend the multi-gap policy to arbitrary A cells or find an obstruction. |
| [32](32-adjacent-guard-obstruction.md) | A can permanently obstruct geometric protection of adjacent e-file gaps despite any first paired neutral B wall. | The obstruction is to the policy class. Pawn and nonneutral wall replies have separate continuations. |
| [31](31-guard-with-earlier-cuts.md) | Two paired replies guard e1–e2 even if either A wall cuts other e-file gaps. Independent verification covers all eligible A cells. | Requires B’s route to e1 to be open at the replies. |
| [30](30-endpoint-guard.md) | Two paired replies protect e1–e2 while the full file e is open. | Stage 31 relaxes the assumption on A’s placements. |
| [29](29-rear-central-cuts.md) | The center race handles every closure behind the descending B pawn and still finishes by half-turn 36. | Cover the first cut of the live suffix. |
| [28](28-distance-closure.md) | A static distance closure gives a sufficient B win test on asymmetric layouts against A with no walls. | Extend to positive reserves or use the certified domain as an exit. |
| [27](27-pocket-preemption.md) | B can win the Stage 26 pocket history by stepping to e5 on half-turn 30 instead of reflecting A’s last wall. | Generalize the preemption decision beyond this branch. |
| [26](26-trapped-mirror-counterexample.md) | Exact reflection with noncentral vertical walls can lose even if B is free after A’s first arrival on the middle row. | Deviate before contact in this branch. |
| [25](25-middle-row-reflection.md) | Reflection is legal for all walls preserving row-5 horizontal edges. Lean and Mathlib check the route-splicing lemma. | Stage 26 precludes a universal exact-reflection prefix. |
| [24](24-pivot-full-rules.md) | B wins the Stage 23 pivot within 20 half-turns under full rules. After e6, only d4 wins for B among 71 legal replies. | Other layouts and reserves remain. |
| [23](23-post-pivot-reflection.md) | At a reachable positive-reserve pivot, continued exact reflection after any pawn reply to e6 loses. | Stage 24 covers unrestricted replies. |
| [22](22-zero-reserve-horizontal-pivot.md) | All zero-reserve horizontal-only reflection pivots are B wins. | Positive reserves and vertical exits remain. |
| [21](21-horizontal-reflection.md) | Row reflection of horizontal walls gives a reduction to first vertical placements and middle-row contact. | Cover all reachable exit states. |
| [20](20-guarded-route-search.md) | Lean and Mathlib verify an edgewise version of suffix protection. Directed graph search finds the protected paths. | Connect the root to a covered set of exits. |
| [19](19-restricted-diagnostics.md) | Bounded tests of fixed A wall vocabularies at initial stocks (2,1) find B wins in the restricted games. | Unrestricted (2,1) remains open in this study. |
| [18](18-lexicographic-pairing-counterexample.md) | A verified wall cut defeats a specified lexicographic wall-pairing policy even with unrestricted B play after that cut. | Other pairing policies have separate obligations. |
| [17](17-straight-finish-with-contact.md) | A protected straight route can certify a win with pawn contact and an endpoint retreat. | Cover additional live-route cuts. |
| [16](16-first-central-wall.md) | B wins by half-turn 36 against all A histories keeping the e-file vertical edges open. | Stage 29 extends this to rear cuts. |
| [15](15-vertical-wall-strategy.md) | B beats all A strategies using only vertical walls and pawn moves. | Stage 16 includes horizontal off-center walls. |
| [14](14-reachable-draw-with-reserve.md) | A reachable draw with stocks (0,1) has independently verified safety policies covering 632 B wall exits. | The reachability prefix uses cooperation. |
| [13](13-reachable-draw.md) | A reachable pawn-only draw has both safety certificates. | The reachability prefix uses cooperation. |
| [12](12-protected-path.md) | Protected routes certify three-half-turn wins with wall reserves. Lean and Mathlib check the suffix lemma. | Cover all adversarial branches from a chosen opening policy. |
| [11](11-two-sided-delay.md) | Each player can prevent the opponent from winning within the opponent’s first ten moves. | Extend to an unbounded safety or a winning policy. |
| [10](10-ten-turn-opening-delay.md) | B can delay A’s standard-root win until at least half-turn 21. | Stage 11 gives the symmetric delay question’s answer. |
| [09](09-opening-delay.lean) | Lean checks a conditional contact inequality. | The general geometric premise remains open. |
| [08](08-certificate-verification.json) | Independent verification checks 187,050 records for a B win within 20 half-turns at one wall each. | Additional opposing actions need new verification. |
| [06](06-one-wall-each.md) | Equal one-wall opening and mirror reply diagnostics. | Only the one-wall inventories are solved. |
| [04](04-wall-layers.md) | Exact decomposition by wall layout and remaining inventories. | Cover the layouts reached by a root proof. |
| [03](03-root-certificates.md) | Lean checks the decreasing-rank and safety certificate rules. | Instantiate them on a root-containing set. |
| [02](02-wall-necessity.md) | Either player loses if committing to use no walls against an unrestricted opponent. | Both players may spend walls in standard play. |
| [01](01-path-progress.md) | Either side can force goal-or-loss termination within a bounded time by moving only its pawn. | Control which goal comes first. |
|---|---|---|





## Solver reduction

- A fixed-board pawn-win certificate lifts to full Quoridor once the opponent has exhausted all walls, even if the contender retains walls it chooses not to use. Lean checks the invariant-restricted lower-game lemma; it does not cover states with remaining opponent walls. [Assumptions and proof](roof-zero-defender-stock-lift.md) · [Lean source/log](roof-zero-defender-stock-lift.lean).

