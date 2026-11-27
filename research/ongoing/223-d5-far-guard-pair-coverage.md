# Stages 221–223. Completing the two west guards with one B wall left

Use the board after A's V(d,3) repair in the half-turn-41 d5 branch. Suppose B's three earlier walls produce a compatible layout with both required routes, A is on c5 to move, B is on g8, h7 or i6, and reserves are (3,1). These squares are the extra three-spend cases from Stage 215.

If adjoining H(a,7) and H(b,8), with any already-present guard counted once, produces a compatible layout retaining both routes, A wins by half-turn 81 from the half-turn-54 arrival.

Stage 221 rechecks the four paired-guard route cases on the far defender envelope. The cases distinguish whether H(c,5) is present and whether V(b,4) or V(b,5) also cuts the b-file approach. The remaining potential hidden walls cannot delete any prescribed route edge without violating at least one goal-route requirement. The pawn envelope excludes occupancy of each next A square and earlier B goal arrival. The checked route ranks are 11, 15, 23 and 19 half-turns.

Stage 222 allows one or both guards to be absent. A places the missing guards in either order. A remains at c5 and B cannot have jump contact before either reply. No projected ordinary B move before the second guard can traverse an edge deleted by either guard. If B moves its pawn after the first guard, its route on the hypothetical layout with both guards still exists at its new position. A can complete the pair on the next turn. The paired-guard checks use the union through two such pawn replies and finish within 23 further half-turns.

If both were absent and B spends its final wall immediately after the first guard, A uses a spent-wall route tree from c5. It treats the first A guard as fixed and the four B placements as observed cuts to resolve when needed. Both trees check all compatible goal-legal layouts and finish by half-turn 79. A rank check at any fully tracked exact leaf covers every projected defender on that layout. If B instead spends the final wall after the second guard, the paired-guard route still applies. The certificate takes at most 27 half-turns from the stated arrival.

## Quantitative scope

Stage 223 enumerates compatible three-wall sets, filters both goal routes, and checks whether adjoining both guards preserves compatibility and both routes.

| Classification | Legal positions |
| --- | ---: |
| Covered by guard completion | 167,925 |
| Pair blocked by geometric incompatibility | 31,751 |
| Compatible pair blocked by route legality | 23,058 |
| Total | 222,734 |

The geometric conflicts are H(a,8) and V(b,8) against H(b,8), and H(b,7) and V(a,7) against H(a,7). Each route-legality failure contains one of H(c,7), V(a,8), V(b,7), or the pair H(c,5) with V(b,6). The checker finds the same cores for all three B squares. It cross-checks 578 bitboard goal masks against coordinate reachability. The counts include legal layouts as an envelope and may include positions outside the actual approach histories.

    $quoridorPy = 'python'
    foreach ($stage in 221, 222, 223) {
        $script = Get-ChildItem -LiteralPath '../ongoing' -Filter "$stage-verify-*.py"
        & $quoridorPy -B $script.FullName
        if ($LASTEXITCODE -ne 0) { throw "Replay failed for stage $stage" }
    }

[Paired route replay](221-d5-far-guard-pair-check.json) · [Guard completion and spent-wall trees](222-d5-far-two-guard-completion-check.json) · [Compatibility and route obstruction audit](223-d5-far-guard-pair-coverage-check.json)
