# Stages 227–232. All far three-spend c5 arrivals win by 83

Replay the half-turn-41 d5 predecessor, followed by B g5 or h4 and A V(d,3). Use the common layout after V(d,3) as the reference. Suppose that after the protected c5 approach A is at c5 on half-turn 54 and B is at g8, h7 or i6. There are exactly three additional B walls compatible with the reference and both required routes exist. A has the turn with stocks (3,1). A forces a win by half-turn 83 against every legal continuation.

The proof partitions the 222,734 legal positions in this envelope.

| Position class | Number covered | Latest finish |
| --- | ---: | ---: |
| Both guards can be completed | 167,925 | 81 |
| V(a,7) family | 7,829 | 71 |
| One-guard policies with a separate last-wall continuation | 44,829 | 79 |
| Additional shared-pair routes | 1,686 | 79 |
| Exact continuations in Stage 230 | 151 | 75 |
| Exact pawn replies composed with shared last-wall trees | 314 | 83 |

Stages 222 and 226 give the first two rows. For the one-guard rows, the reference retains a specified one- or two-wall subset from the actual layout. A can place the prescribed guard if it is compatible and both routes remain. If B moves its pawn, the verifier projects every such destination and checks a finish on the reference board. The route must also be open on the actual board after the guard. Future cuts that fail a required route in the larger reference graph fail after any other deletions. If B spends the last wall, Stage 222 covers the resulting board after the guard. When the prescribed guard is already present, the verifier checks the route from the initial defender squares without spending a turn.

Stage 229 branches on pairs shared by the remaining layouts. It also checks some routes directly through the turn on which A places the guard. After the 151 exact replays in Stage 230, Stage 232 checks all 314 remaining positions. It verifies the first move, then uses an exact continuation against each legal B pawn reply. The corresponding last-wall policy for b5, c4, c6, H(a,7) or H(b,8) independently covers every placement. In the pawn cases A's position immediately after the first action, the exact board, and the remaining stock are all verified. A uses only pawn moves on the spent-wall route-tree branches. The c6 tree includes bounded pawn checks over compatible fourth-wall completions.

Thus the three-spend layer is complete for B's g5 and h4 replies. The baseline f4 projection still supplies its earlier certificates. The sole remaining layer for these two immediate replies consists of the two-spend positions at h8 and i7. In that layer Stages 219–220 cover every pawn answer to the prescribed first actions and every continuation in the eighteen exceptions. B wall answers to those first actions remain to be covered.

    $quoridorPy = 'python'
    foreach ($stage in 227, 228, 229, 230, 231, 232) {
        $script = Get-ChildItem -LiteralPath '../ongoing' -Filter "$stage-verify-*.py"
        & $quoridorPy -B $script.FullName
        if ($LASTEXITCODE -ne 0) { throw "Replay failed for stage $stage" }
    }

[Guard assignment audit](228-d5-far-one-guard-coverage-check.json) · [Shared-pair routes](229-d5-far-shared-pair-routes-check.json) · [First exact replays](230-d5-far-three-spend-exact-check.json) · [Last-wall trees and final replays](232-d5-far-three-spend-residual-check.json)
