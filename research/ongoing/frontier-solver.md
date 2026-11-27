# Exact winning-strategy search for the first live cut

The standard 9×9 opening with ten walls per side remains open. This tool searches full legal pawn and wall play from a supplied, replayable prefix. JavaScript searches increasing finite horizons, memoizes by board layout, wall inventories, pawn squares and turn, and merges left–right reflections. A node or layout cap leaves the outcome unknown. When both wall inventories are empty, the solver determines the exact result from the pawn-move graph and emits a winning strategy or two safety strategies. A separate Python program replays each prefix and checks the emitted strategies. For a win it reconstructs every legal opponent action and requires a strictly decreasing rank along each certified continuation. For a draw it checks both strategies that prevent the opponent from winning, including positions revisited indefinitely. The existing Lean theorem proves that such a certificate implies a bounded win for an arena. These concrete files were checked in Python. Instantiating the arena and the board legality generator in Lean is a separate step.

| Case | Result |
|---|---|
| Zero-wall initial position | B forces a win within 16 half-turns. The verifier checked 159 positions and 335 transitions. |
| Stage 17 contact with reserve walls (7,7) | B forces a win within three half-turns. The verifier checked 57 positions, 164 transitions, and 104 wall replies. |
| Stage 13 reachable draw | Draw. The verifier checked both safety strategies, over 395 positions for A and 173 for B. |
| Stage 44 late cuts with stocks (2,10) and (5,9) | Verified prefixes. Full outcomes remain open after the search caps. |
| Stage 45 sparse cuts with stocks (9,10), including a reflection | Verified prefixes. Full outcomes remain open after the search caps. The reflected pair has identical search counts. |
| e7/e2 sparse cut, B limited to one wall | A forces a win within eight half-turns. The verifier checked 1,335 positions, 2,746 transitions and 861 wall replies. |
| e6/e3 sparse cut, B limited to one wall | A forces a win within ten half-turns in the targeted search. The independent verifier checked 3,909 positions, 8,680 transitions and 2,209 wall replies. |
| Stage 48 additional e6/e3 cut at gap 1, stocks (9,10) | The prefix replayed legally. Both win searches reached their caps. |
| Stage 49 two-wall obstruction, stocks (9,8) | Both win searches reached their caps. |
| Same obstruction with B out of walls | A forces a win in nine half-turns. |

The recorded batch used a 21-half-turn ceiling, a budget of 8,000 visited nodes per side per case, and a cap of 25,000 wall layouts per search. The exact win results use the computed rank. The separate e6/e3 run used ceilings of 10 half-turns, 80,000 visits, and 120,000 wall layouts per side. [Targeted verification](frontier-stage50-verification.json). Negative horizon results are search diagnostics. The verifier checks reachable prefixes and emitted strategy certificates.

Stages 50 and 51 give three sparse full-stock exits up to reflection. Limited to one remaining defender wall, the independent checker certifies first-player wins within 8, 10, and 10 half-turns. The deeper gap-1 result is in [the Stage 51 verification](frontier-stage51-verification.json).

The independent Stage 53 geometry check examined 12,986 wall-pair and pawn-location configurations. All 206 one-step obstructions admitted a two-step lateral bypass to an open goal file. This check establishes geometry. The Stage 52 race conditions still apply when deciding who gets to the goal first. [Geometry check](frontier-two-wall-geometry.json).

Run these commands from this archive directory.

```powershell
node frontier-solve.mjs frontier-cases.json frontier-results.json 21 8000
& 'python' frontier-verify.py frontier-results.json
```

A shortest-path bound accounts for pawn separation before the first possible jump and cuts off a branch when its remaining moves cannot cover the distance to the goal. Lean checks the arithmetic step in [frontier-edge-budget.lean](frontier-edge-budget.lean). The search can next apply fixed-layout retrograde analysis inside branches as walls run out, and use the Stage 47 continuations to order the sparse cuts. A standard-opening certificate would need complete adversarial coverage of the exits under an opening strategy. Verifying the partial certificates in Lean can proceed in parallel with that coverage.

## Route certificate compression

The projected-route verifier groups wall replies that miss a prescribed ordinary pawn route. It spends a defender wall and a half-turn for each group action and includes diagonal jumps enabled by hidden walls even after the reserve reaches zero. It requires a win against every projected reply and returns unknown if any route cut is uncovered. For the full-stock Stage 48 gap-1 seed, 118 of 124 legal first wall replies share the group branch. Six cut the route, and a concrete pawn-only race also beats the unmodified route.

A separate reachable fixture has a two-half-turn first-player win. Its explicit certificate contains 65 positions and checks 122 wall replies. The compact route certificate verifies the same win with six projected positions. The regression suite also rejects a proposed opening certificate that omits the cut or the defender's goal arrival.

[Compression proof](parallel-certificate-compression.md) · [Checks](frontier-route-check.json) · [Compact certificate verification](frontier-route-verification.json)

## Optional cooperative pawn-reachability cutoff

The new `race` option is research-only. It tests whether the proposed winner can even reach the target with cooperative pawn movement on the **current** open-edge graph. Neither pawn needs to spend wall stock to stay. When a pawn is adjacent to the other pawn, both the straight landing and every open perpendicular landing are allowed, regardless of straight-jump priority. The runner must reach its goal before the other pawn reaches theirs.

**Soundness.** Replay the pawn squares and turn of a real winning play within the horizon. Every real wall turn projects to a stay. Every ordinary move projects to an open edge of the current graph, and every straight or diagonal jump projects to two open edges through the other pawn. A future wall cannot have created either of those edges. It can make a previously forbidden diagonal legal by deleting the straight landing edge, which is why the relaxation deliberately includes that diagonal from the start. The real winning play never visits the rival goal as a terminal action, so the entire projected trace is included. Therefore if the relaxation is exhausted without a target reach, there is no bounded real win at that state. A relaxed reach or an exhausted auxiliary search budget never rejects the real branch.

For cost control the extra check runs only when a jump is necessary to reach the goal within the horizon. Running both variants at 21 half-turns, 8,000 main-search visits, and 25,000 layouts per side produced the same four win certificates, one draw certificate, and seven unknowns. The independent Python verifier accepted all 12 case prefixes and the five emitted certificates. The new option ruled out bounded wins two half-turns deeper at the same caps in three full-stock cases:

| Case | Side tested | Old completed horizon | New completed horizon |
|---|---|---:|---:|
| Stage 44 latest cut after correction | A | 12 | 14 |
| Stage 45 e6/e3 cut | B | 5 | 7 |
| Stage 48 farther e6/e3 cut | B | 5 | 7 |

A completed horizon is a bounded search result, not an opening proof or an independently checked negative certificate. All three full-stock outcomes remain open. In one sequential run while training was active, elapsed time was 3.9 seconds without and 4.3 seconds with the option. This is not a speed benchmark; the old mode remains the default. The independent breadth-first reference agreed on 666 queries (326 reachable and 340 unreachable) and also tests a wall-enabled diagonal and an exhausted auxiliary budget.

[Cutoff source](frontier-relaxed-race.mjs) · [Cutoff regression](frontier-relaxed-race.test.mjs) · [Baseline](frontier-race-baseline.json) · [Experiment](frontier-race-experiment.json) · [Certificate verification](frontier-race-verification.json)

The cap shifted to layout generation in some improved cases. To extend the exact search, investigate grouping wall replies by their effects on the short race, with an independently checked fallback for geometry-changing replies, rather than raising the raw caps indefinitely.


## Packing the defender's last wall into one exact search

On the frontier where the attacker uses only pawn moves and the defender may place one more wall, the solver represents every compatible post-wall layout by its own bit. Open edges have layout masks. Straight-jump priority and diagonal fallback are checked separately in each bit. On an attacker turn take the union of layouts with a legal winning move; on a defender turn discard layouts with any legal reply that refutes the win. Thus the attacker's move can depend on the observed wall. Before placement, the location of the defender's last wall is not fixed: reconstruct every legal wall at the current pawn pair using both goal-component masks, spend the turn on the placement, and require the post-wall result to cover all those bits. Pawn replies are also covered, including paths where the defender keeps the wall for a later turn.

[Lean recurrence](frontier-parallel-last-wall.lean) · [Lean output](frontier-parallel-last-wall-lean.log) · [Prototype](frontier-parallel-last-wall.mjs) · [Scalar Python reference](frontier-parallel-last-wall-reference.py) · [Parity results](frontier-parallel-last-wall-check.json)

Lean checks the abstract per-layout recurrence and the universal wall-coverage test. It does not formalize the JavaScript implementation or Quoridor move generation. The independent Python reference and JavaScript agreed on 784 query results across 40 boards and both attacking sides, including 79,776 individual valid layout values and both wall-enabled diagonal-goal regressions. The auxiliary cap returns inconclusive rather than a negative result.

[Independent certificate replay](frontier-parallel-last-wall-certificates-check.json) confirms three B wins with remaining stocks (A=1, B=0), including **both Stage 44 latest-cut positions in seven half-turns**. The two checks replayed 103 and 108 wall replies respectively. By reserve monotonicity, those two strategies still work if B has extra walls to leave unspent while A has at most one. This does not cover the actual standard-opening inventories (2,10) and (5,9); both remain open. With A=2 and B=0 the bounded follow-up found no win by half-turn 9; that is a search diagnostic, not a certificate for the indefinite game. The old browser solver is unchanged. Next: seek two-wall coverage or a way to reduce the earlier legal reply tree to one-wall states. Measure any browser use separately within the existing budget.


## Final-move wall footprint

The optional `finish` cutoff applies at a defender node with two half-turns remaining, after every legal pawn reply has passed. Look for one hypothetical legal goal move with the pawns where they are now. Retain only compatible wall slots that delete at least one edge traversed by this move. A pawn step has one traversed edge; straight and diagonal jumps have two. Each edge belongs to at most two slots, so there are at most four candidate cuts. Still check exact placement legality and all available finishes for every retained cut. If there is no witness, enumerate the normal wall list.

A wall leaves the pawn positions fixed and only deletes edges. If neither traversed edge of the chosen move is deleted, a pawn step or straight jump stays legal. For a diagonal, the required straight landing was already closed or off-board; placing a wall cannot reopen it. Thus each omitted legal placement has a one-half-turn winning continuation. The proof extraction pass expands all omitted placements and checks that they admit a finishing move; the independent Python checker then reconstructs all replies as usual. The shortcut does not treat a failed or capped search as a proof of non-loss.

**Equal-cap comparison.** With 21 half-turns, 8,000 visits and 25,000 layouts per side, `race finish` and `race` found the same four wins and one draw; all five certificates passed independent replay. On the full-stock Stage 45 e7/e2 cut and its reflection, the completed A-win exclusion horizon extended from six to eight half-turns. Those positions remain unresolved. In the Stage 17 regression, five search visits instead of 57 found the same three-half-turn win, and the exported certificate still includes all 104 wall replies. Total elapsed time in this one run was about five seconds while training was active, not a general speed benchmark. The shortcut remains optional; it has not been added to the browser.

[Footprint implementation](frontier-finish-cuts.mjs) · [Regression tests](frontier-finish-cuts.test.mjs) · [Equal-cap result](frontier-finish-cuts-experiment.json) · [Independent replay](frontier-finish-cuts-verification.json)

The regression sampled 3,690 pawn/turn configurations and confirmed all 156,433 skipped compatible placements retained an immediate finish, including both mirrored diagonal cases. A useful next step is to protect a small adaptive continuation rather than a single action. That needs either a checked per-state footprint or a conservative projection that allows a defender wall to enable new diagonals. Protecting only the attacker's intended edges over several turns is insufficient.


## Bounded adaptive wall envelope

Fix a legal entry state, a finite horizon, and an attacker restricted to pawn moves. On the entry graph, trace all pawn pairs and turns using ordinary steps, optional stays, and every nonbacktracking two-edge jump via the other pawn. Ignore straight-jump priority in this relaxation. Stop expanding a play on goal arrival. Mark every open approach edge inspected at a reached pair, and when the other pawn is the adjacent cell, mark all its open incident edges (including the straight landing edge). Classify each wall compatible with the entry layout as visible if it deletes any marked edge, hidden otherwise.

In the projected game, keep the exact pawn move rules and all visible placements, with compatibility and both route tests checked on the board omitting hidden walls. A hidden placement projects to a stay that spends one defender wall and one turn. For a conservative check the model permits that stay whenever stock is positive and at least one hidden template exists; it need not track whether a particular hidden placement remains possible.

Soundness: Every real pawn history falls inside the relaxed envelope, since later walls only delete edges and any later enabled diagonal is already in the relaxation. For pawn moves in that envelope the actual and projected boards agree on every inspected edge: omitted walls cannot delete it, even when it is inspected to decide straight-jump priority rather than traversed. An actual visible wall satisfies the projected compatibility and route tests, since omitted walls only introduce conflicts and delete paths. Each real reply is represented, each projected attacker pawn action lifts to the real board, and the horizon strictly decreases. Thus a verified projected win transfers to unrestricted defense at that entry. A negative answer or cap in the projection need not transfer. Keeping attacker placements would require separately proving their geometry and path legality on all represented boards; this construction does not do so.

The separate coordinate-based Python checker reconstructs the envelope and the full projected defenses. It accepted four known wins, including the three-half-turn contact win with all actual remaining walls (57 explicit states versus 29 projected states), and rejected a missing row and a misclassified wall. It also checks that an edge controlling a wall-enabled diagonal is included.

A separate certificate establishes a **six-half-turn A win from a legal ten-walls-each opening history**, at e6/i9 with B to play and actual remaining stock (7,7). It is a constructed test of grouping over several turns, not an opening strategy. The checker replayed 12,461 projected states, 30,787 visible wall replies and 904 grouped wall turns. On the branch where B uses all three turns to place hidden walls, 59 eligible slots preserve both explicit routes. A direct combinatorial check counts 28,843 compatible triples and hence **173,058 legal ordered histories** represented by that one branch. This is a lower bound for one trace, not the total tree size. The sparse and late full-stock cuts in the frontier suite yielded no new win with this model. A long horizon makes the envelope visible area grow, so a useful refinement is staged local envelopes with certified exits rather than a single broad horizon.

[Generator](frontier-adaptive-wall-envelope.mjs) · [Independent verifier](frontier-adaptive-wall-envelope-verify.py) · [Frontier verification](frontier-adaptive-wall-envelope-check.json) · [Three-turn fixture verification](frontier-adaptive-wall-envelope-multiturn-check.json) · [Count and replay](frontier-adaptive-wall-envelope-count.json)

