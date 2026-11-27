# Stage 118. A protected policy for the immediate third wall

Use the Stage 100 approach through half-turn 54. Suppose B has placed exactly two walls by then, both drawn from the 32 slots in the audit. Every legal arrival on one of the 470 projected compatible pairs is an A win. A starts b5. After an immediate B pawn move, Stage 113 supplies the continuation. After an immediate B wall, the policy here wins by half-turn 71.

The reference position has the walls through the V(d,3) repair and all fifteen four-step defender endpoints. The proof checks a plan for each wall B can play immediately after b5 on that reference. Most plans use at most one A wall and an ordinary pawn route. After H(a,7), A places V(b,8) and chooses a plan after the next B reply. The checker tests 81 wall observations, including H(a,7), and 75 wall or pawn observations after V(b,8).

Put every pawn route edge, every detour edge for a leaf wall, and every goal path edge for V(b,8) in a protected set. An eligible early wall avoids all 63 protected edges and conflicts with none of A's prescribed placements. This condition protects A's ordinary routes and restores both goal routes whenever A spends a wall. Indeed, for a leaf wall, replace any traversal of a deleted edge by its recorded detour. The protected detours exist on the actual board with both early walls present. For V(b,8), the recorded goal paths give direct witnesses. Any B placement compatible and legal on the actual board is also compatible and legal on the reference. The projection includes both jumps regardless of straight-jump priority, so any added diagonal is included. These properties allow every reference branch to transfer with the same bound.

The certificate includes the exact reachable example with H(f,4) and H(h,4). Stage 119 restricts the required protections to the branch that B can actually take and simplifies the test for V(b,8).

```powershell
Set-Location '../ongoing'
& 'python' -B '118-verify-seam-hidden-wall-family.py'
```

[Checker](118-verify-seam-hidden-wall-family.py) · [Replay](118-seam-hidden-wall-family-check.json)

