# Stage 123. Full-rule wins after the H(a,8) start

Use the Stage 100 approach through half-turn 54, with exactly two B walls placed after V(d,3). Suppose the early pair is one of the 73 layouts for which Stage 113 prescribes H(a,8). In these layouts, V(b,5) closes c5–b5 and H(a,8) is legal at each projected arrival. A places H(a,8) and wins by half-turn 79 against every legal continuation. Stage 113 covers an immediate pawn reply. The new checker covers every immediate wall and verifies a finish by half-turn 77 in that branch.

The verifier reconstructs the exact board for each pair and each compatible B wall. It retains a projected B square when both required goal routes exist. The default plan is the Stage 110 policy, with the west detour after H(c,5) and the listed exceptions for other placements. If the policy wall is already present, omit that action. The certificate gives alternate plans in 340 of the 5,141 immediate wall observations. Each alternate is an ordinary route with at most one optional A placement. It is replayed on the actual layout with both early walls present. The pawn projection includes all one-edge moves and all two-edge paths through A, including a diagonal enabled by a later wall.

The verified two-wall total is now 2,300 of the 3,139 projected layouts. Among the 839 remaining layouts, 764 start b5 and 75 start c6 in the Stage 113 pawn-reply certificate.

```powershell
Set-Location '../ongoing'
& 'python' -B '123-verify-seam-ha8-two-wall-win.py'
```

The default command replays without searching. The optional `--generate` argument builds the certificate using the bounded route family.

[Checker](123-verify-seam-ha8-two-wall-win.py) · [Alternate-route certificate](123-seam-ha8-two-wall-win-check.json)

