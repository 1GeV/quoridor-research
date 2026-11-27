# Turn sixteen on an outer file with four attacker walls

**Completed result.** The three-placement wrapper excludes every four-wall outer-file win by attacker turn 16 in either move order. Among 9,336,404 compatible four-wall layouts, the canonical defense admitted such a win on 30 layouts, comprising 58 combinations of layout, edge and move order. All 58 are covered. Combined with the separately completed canonical off-boundary proof and the zero-through-three-wall checks, this excludes any win by turn 16 with at most four attacker walls. The five-through-seven-wall cases remain open in general. [Outer census](parallel-root16-outer-census.json) · [Canonical winning cases](parallel-root16-outer-canonical-0-125.jsonl) · [Repair replay](parallel-root16-outer-verified.json)

## Strategy and safety proof

Follow the canonical guard-and-stop defense until a guarded defender turn admits the following certificate. Use both edge directions in a fixed order. A certificate prescribes up to three legal defender placements. After each placement every legal attacker reply must lead to a shorter certificate or to a position safe for shuttling. The choices use the observed board, pawn positions, stocks and attacker turn. They do not require knowing the attacker's future walls or which edge it intends to use. After accepting a certificate, keep its edge and decrease the remaining depth on every defender placement. The entry point is `chooseOuterRepair`; subsequent replies use `continuation`. [Policy implementation](parallel-root16-outer-policy.mjs)

A shuttle exit has t+d>16, where t counts attacker turns already played and d is the ordinary distance to the attacker's goal row. The defender stays on the guard's protected back-row edge. The attacker has only ordinary moves until a possible final diagonal jump, whose entry rung already reaches the goal row. Future walls only delete edges. Hence the attacker needs at least d more turns regardless of its inventory.

The certificate tests both static routes and the defender's inventory before each placement. It rejects an immediate attacker win. It checks all pawn moves including jumps, and all legal attacker placements up to the full ten-wall stock. A whole layer of attacker placements is covered at once if spending the turn already gives the strict distance exit even before deleting the wall edges. Induction on the number of remaining defender placements proves safety through turn 16 from any accepted switch. Restricting the defender's candidate slots restricts only which certificates the procedure finds.

An attack that beats the new strategy by turn 16 must therefore have followed the canonical strategy throughout. This lets the outer-file census check just the layout, side and move-order combinations where the canonical strategy admits a win. Searching west and east separately in that check is sound. If both certificates are available the deployed policy may accept either, and every accepted certificate covers all later moves toward both edges.

## Counterexample to the single-wall distance switch

Even testing every legal wall after guard installation can miss the deadline. The following attacker-first moves beat that wrapper. After d1, c1, b1, the attacker plays V(b,1), V(a,3), V(a,5), b2, V(a,7), then a2 through a9. The canonical defender plays H(d,8) on turn 1 and H(b,2) on turn 7, and otherwise shuttles. After the eighth attacker turn the best ordinary distance over all defender wall choices is eight. On each later guarded turn the largest t+d remains exactly 16. On guarded turns 2 through 7 its values are 12, 12, 13, 14, 15, 15. The strict switch therefore never fires. A coordinate-based Python checker replays every canonical response and tries all 128 slots with both goal routes. [Full trace](parallel-root16-outer-instant.json) · [Independent checker](parallel-root16-outer-instant-check.py) · [Per-turn maxima](parallel-root16-outer-instant-check.log)

Against the all-slot witness above, the adaptive policy can play H(b,8) after V(a,3) on attacker turn 5. Among the 114 immediate legal replies, its next action is H(a,7) on 108, H(a,6) on two and an immediate shuttling finish on four. Run the checker with `--strict --example-instant` to regenerate those counts.

The earlier top-wall-only rule also misses a different ordering of those walls. The attacker begins e2, d2, c2, b2, then places its four walls while still on b2. For that prefix the adaptive repair can start with H(a,4) after the fourth attacker turn. [Earlier rule's counterexample](parallel-root16-outer-original.json)

## Why the outer-file census covers retreats, timing and both edges

With exactly four wall turns, an attacker has at most twelve pawn turns. Eight rank increases are required. Visiting file a or i in a live position from e1 consumes four ordinary lateral steps. Thus every winning outer-file trace uses exactly four outward steps in the same direction, eight rank advances, and no retreats. Returning inward is impossible. The final crossing is ordinary, since the guard pawn shuttles on d/e or e/f, away from the outer files. A diagonal that only *lands* on an outer goal square would belong to the user's interior-live-square convention; the central guard also rules out that geometry here.

The checker streams every geometrically compatible four-wall set. A first filter uses the timed straight-crossing test and permits arbitrary outward progress at each gap. A second filter propagates the file and the number of extra stops remaining along the current rank. It permits all first-rank lateral allocations. For each later rank it considers both compatible guard choices at the top. It allows a stop to be skipped whenever legality is uncertain, and allows compatible stops at either anchor regardless of priority or global route legality. A local bypass forces a placement only if it survives all final attacker walls in that strip and the earlier defender placements at that same gap. A real defender placement must coexist with the final attacker set. Newly added defender walls forbid a crossing via the rungs they cover. Successful extra placements consume an allowance, and the row-2 delayed-guard case gets an additional permissive skip. These relaxations retain every real attack. [Row filter](parallel-root16-outer-rows.mjs) · [Enumeration and exact replay](parallel-root16-outer-four.mjs)

The remaining replay follows the actual guard, lower-anchor priority, extra-stop counter and legal placement rules. It permits both outward and forward pawn moves and every ordering of the four designated walls, with no assumption that a wall preceded a crossing. Negative memoization in the repair replay stores only fully exhausted states. The finite computation shares the JavaScript board primitives with the existing solver. The separate Python replay verifies the one-wall counterexample.

The timed filter kept 1,436,750 layout/edge pairs. The row filter reduced that to 279,792 pairs, yielding 559,584 exact canonical move-order checks. These visited 84,740,769 search states across the checks. The final repair pass examined both move orders on the 30 winning layouts, reproduced all 58 canonical cases and found zero surviving patched cases. It visited 63,665 states across the canonical and patched searches and discharged 7,691 candidate continuations at certified switches. The two independent off-boundary batches form the complement used above. [First interior batch](research-root-delay-16-four-0-24-timed-interior.json) · [Second interior batch](research-root-delay-16-four-24-125-timed-interior.json)

## Reproduction

The short repair replay uses the supplied winning-case list. The full census regenerates that list. Both commands run in one process and stream their output. Heap limits below refer to JavaScript old space.

```powershell
node --max-old-space-size=72 parallel-root16-outer-four.mjs 0:125 --strict --retained
node --max-old-space-size=80 parallel-root16-outer-four.mjs 0:125 --census
& 'python' -B parallel-root16-outer-instant-check.py
```
