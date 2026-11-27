# Stages 245–252. A westward approach after V(d,4)

Replay the 41 half-turns in the Stage 244 history. A is on d5, B is on g4, B moves next, and both players have four walls. A seeks row 9 and B seeks row 1. Use standard wall compatibility, require each player's ordinary graph route to its goal after each placement, and use straight-jump priority. The history includes the late V(c,8) reply. [Exact history and original coverage](244-d5-wall-first-stock-transfer-check.json)

## Three blockers and their common crossing

The three uncovered B moves at half-turn 42 are H(d,3), H(d,4), and V(d,4). In each layout, removing d3–c3 leaves both pawns in a 36-square component with neither goal row. This is the only edge out of that component. The checker tests all compatible placements that delete it. V(c,2) is the only such placement, and its deletion would leave either pawn still in this component without a route. The east-side entrances to d3 are e3 alone for H(d,3), and e3 or d4 for the other two placements.

If A is at d3 and B is at c3, A takes b3 by a straight jump if c3–b3 is open. Otherwise A takes c4 diagonally. Since c3–c2 is already closed and A has a route to row 9, at least one of c3–b3 and c3–c4 must be open at this position. If B stands at d3, an open approach from e3 gives a straight jump from e3 to c3. An open approach from d4 gives the diagonal to c3 because d3–d2 is already closed. The placement and route tests apply to all further legal additions, since these add conflicts and remove edges. [Stage 247 geometry replay](247-d5-western-gateway-check.json)

Stages 245–246 tested short predetermined paths to c5 or b5. Stage 248 tested paths to d3. After V(d,4), going straight to d4 covers 83 of 85 B replies for the d3 target. H(c,3) and H(d,3) are the two exceptions. A's H(c,5) covers all 81 B replies for the same target. The recorded path families give zero covered replies for the tested H(d,3) and H(d,4) starts. The search bounds leave other methods of approach open. [Stage 246 route audit](246-d5-three-blockers-adaptive-entry-check.json) · [Stage 248 replay](248-d5-western-gateway-entries-check.json)

## Universal approach after V(d,4)

After B V(d,4) on 42, A can choose either H(d,5) or H(c,5) on 43. Both legal moves delete d5–d6, so d5 has only the exit to d4. Against every legal B continuation, A can then follow d5–d4–d3–c3 on 45, 47, and 49. At A's next turn, inspect whether H(c,3) is present.

| Observation after half-turn 50 | A's remaining route | Position at A's next decision |
| --- | --- | --- |
| H(c,3) absent | c3–c4–c5 | c5 after 54 |
| H(c,3) present | c3–b3–b4–b5 | b5 after 56 |

The proof checks the entire route to c3 against compatible future placements. At each intermediate B turn, if either player's goal is unreachable on the larger reference graph after a proposed cut, the cut is illegal on the actual graph. At d5 the remaining route edges are protected by the required A goal route. At d4 it is the same after accounting for the dead end d5. The gateway is protected at d3 by the preceding component argument. The projected B sets verify that all those ordinary steps are unoccupied when taken.

At c3, H(c,3) is the sole compatible placement that could delete c3–c4 and leave A with a goal route at c3. If H(c,3) is present, the H(c,3)/V(b,3) pair would remove A's route from c3 to row 9. The c3–b3 edge is therefore open. The checker tests the other edges after A leaves c3 against the same route-legality criterion, using H(c,3) in the reference for the b5 branch.

In each check, a B pawn action preserves the count of B wall spends and follows an open single edge or any open two-edge path through A. The latter deliberately includes diagonals whose straight jump could later be disabled. A B placement adds one to that count and leaves B in place. Induction shows that all actual B positions lie in their corresponding layers. No layer reaches row 1 during the approach. The replay records projected defender squares and ordinary distances at the endpoints. These distances count graph edges. Jumps require a separate timing argument in any subsequent finish.

H(d,5) keeps c5–c6 open in its reference and has 80 legal immediate B replies. H(c,5) deletes c5–c6 and has 81. The bound and the projected defender layers agree for the two setups. Both leave A with three walls and B with three minus the number of additional placements recorded in the layer. [Stage 249 verifier](249-verify-vd4-locked-western-entry.py) · [Projected layers](249-vd4-locked-western-entry-check.json)

## Full-rule finish with B out of walls at b5

In each setup, if B has spent all three remaining walls by the b5 decision at 56, A forces a win by half-turn 69. Each replay uses a nine-node tree on reference layouts. H(c,3) is known and two further B placements can be present. At each node, the selected route is checked on the reference board for every projected defender square that retains a B goal route. A follows that route when none of the still-untracked walls cuts it. Otherwise A adds a present cutter to the reference and takes the corresponding child, restarting selection at the same turn. Each such refinement adds one of the at most two untracked walls. Future B moves are pawn-only. The route checker overapproximates all of them, including all open two-edge paths through A. This proves the action sequence and deadline for every compatible placement history in the specified layer.

The same tester left c5 open even when B had no walls. In its bounded c5 proof attempt the unresolved cores include H(a,7)/H(b,8)/V(b,4) for the H(c,5) setup and H(b,7)/V(b,4)/V(b,6) for H(d,5). The failed checks use a projected defender set and a capped pawn-only fallback. An attacker wall or a different policy remains available at those leaves. [Stage 250 verifier](250-verify-vd4-exhausted-western-entry.py) · [Stage 250 certificates](250-vd4-exhausted-western-entry-check.json)

## One further protected step under H(d,5)

Stage 251 checks the H(d,5) setup at both western decisions. At c5 after 54, A can take c6 on 55. At b5 after 56, A can take b6 on 57. Every incoming layer excludes B from the destination. For every compatible wall cutting either prescribed edge, the checker tests A's current route to row 9 and all projected B positions' routes to row 1 on the graph with just that wall added. At least one required route fails. Accordingly the edge is open even when the earlier history contains untracked walls. The next B reply is projected with the same jump and wall-spend rules. [Stage 251 verifier](251-verify-vd4-sixth-rank-entry.py) · [Sixth-rank envelopes](251-vd4-sixth-rank-entry-check.json)

Stage 252 closes the entire resulting c6 layer with zero B walls by half-turn 83. It covers every compatible layout with three B walls beyond the H(d,5) setup and every projected defender square on that layout with a legal route. This is a superset of the actual exhausted arrivals. The reference tree has 25 nodes. Its route leaves use the previous argument. At the exact-layout leaves, bounded pawn minimax supplies a rank of at most 27 further half-turns. On A turns the recurrence requires one successor, on B turns it checks all legal pawn successors, and positive finite rank decreases on each move. The verifier visits 14,833 bounded pawn states. The recurrence is valid in full rules because B can play only its pawn and A may choose to leave its own walls unspent. [Stage 252 verifier](252-verify-vd4-c6-exhausted-finishes.py) · [Certificate](252-vd4-c6-exhausted-finishes-check.json)

## Reproduction and scope

```powershell
$archive = '../ongoing'
$python = 'python'
foreach ($stage in 247, 248, 249, 250, 251, 252) {
    $script = Get-ChildItem -LiteralPath $archive -Filter "$stage-verify-*.py"
    if ($script.Count -ne 1) { throw "Expected one verifier for stage $stage" }
    & $python -B $script.FullName
    if ($LASTEXITCODE -ne 0) { throw "Replay failed for stage $stage" }
}
```

The c6 layers with one to three B walls and the b6 layers with one or two remain obligations. The Stage 244 predecessor still has three uncovered immediate replies. Earlier V(c,8) play and the fixed standard opening remain open.
