# A fixed-path victory certificate with walls still in reserve

Let G be the current static wall graph of a legal nonterminal two-player position. Let runner A start at p₀ and opponent B at q. Let δ be 0 when A is to move and 1 when B is to move. For each player use that player's actual goal row. Distance in G between disconnected cells is infinite.

Take an open path P = (p₀,…,p_L) in G, where L≥1 and p_L is its first cell in A's goal row. The following finite checks imply that following P wins within 2L−1+δ half-turns, whatever B's reserves.

1. For each geometrically compatible wall w touching the path, compute G−w by deleting just the edges of w from G. Let j be the index of the last edge of P deleted by w, numbering edges from 0. None of p₀,…,pⱼ can reach A's goal row in G−w.
2. For every 0≤i<L, the distance from q to pᵢ in G exceeds i+δ+1.
3. The distance from q to B's goal row in G is at least L+δ.

Geometric incompatibilities persist because walls are permanent. The guard in check 1 uses the static route rule with occupancy ignored. It can omit walls geometrically unavailable in the current layout, regardless of the player's location.

## Proof

At any time before the runner's next prescribed step, let i be its current path index. The suffix of P starting at pᵢ is open initially. A pawn move along its first edge leaves a shorter suffix open. If B uses a compatible wall to cut any edge of this suffix, the last cut index j is at least i. Check 1 says pᵢ cannot reach A's goal row in G−w. The graph after the actual wall is a subgraph of G−w, because the actual graph may also include earlier walls. Such a wall violates the static route rule. Therefore every legal B wall preserves the current open suffix.

Consider the actual play, inducting until A takes the Lth step or the game ends earlier. Before the first jump is possible, every B pawn move follows a single edge of G. When A is at pᵢ before its next prescribed step, at most i+δ B turns have elapsed. This also bounds the completed B turns immediately before a B move with A at this path index. If the pawns were adjacent via an open edge at any such point, the B pawn trajectory followed by that edge would give a walk from q to pᵢ of length at most i+δ+1. Check 2 prevents adjacency. Thus no jump becomes possible, and no B pawn occupies the next cell of the prescribed open suffix when A moves. This establishes legal replay by induction.

A has taken L ordinary steps at half-turn 2L−1+δ, with no more than L−1+δ B moves before that step. Check 3 excludes an earlier B goal because its pawn has followed edges of G singly. A therefore wins upon reaching p_L. The proof applies to either side as the runner with its own goal row.

## Certificate verification

Verify P in the current graph. Run breadth-first search from B's current cell once for checks 2 and 3. For check 1, filter the at most 128 wall slots by geometry and intersection with P. For each surviving wall, run breadth-first search from A's entire goal row in G−w and compare its reachable set against the prescribed prefix. The prospective wall has two edges, each contained in at most two wall slots on a standard board, and each step of P belongs to at most two candidate walls. Thus there are at most min(128,2L) single-wall graphs to check. Neither future wall sequences nor B pawn histories are enumerated.

The Lean file verifies suffix preservation under arbitrary prior deletions and the route rule. The cone and race argument above and the finite board examples are separate checks. Lean 4.32.0 loaded Mathlib's SimpleGraph connectivity module from the existing installation.

## Two legal standard-board histories

In the first history, each player has eight reserve walls. A is at e7 and B at i7, with A to move. H(c,7), H(f,7), H(c,8), and H(f,8) make all four horizontal attacks on e7–e8–e9 overlap existing walls. A wins in three half-turns. This certifies the continuation for all legal B actions.

In the second history, each player has six reserve walls. A is at a7 and B at e7, with A to move. The walls V(b,1), V(b,3), V(b,5), V(b,7), V(c,8), H(b,8), V(a,6), and V(a,8) separate the two pawns. H(a,8) would cross V(a,8). H(a,7) is geometrically compatible. It would cut the only route from a7 to A's goal row, so it is illegal. A wins in three half-turns via a8 and a9. These example claims begin at positions reached by the listed cooperative histories.

## A counterexample to checking only p₀

Take A at d7 and B at i7 with A to move, and walls V(c,7), V(d,6), and H(c,6). Consider the simple open path d7–d8–e8–e7–f7–f8–f9. At d7, A's only exit is d8. The compatible wall H(d,7) would cut d7–d8 and e7–e8 and is currently illegal. After A steps to d8, B can legally place H(d,7). A can still reach d9, and B retains its i-file path to row 1. The prescribed suffix is then broken at e8–e7. Thus a single check at the initial pawn position can miss a future legal wall. All three positions and histories are reproduced by the checker.

The certificate can label winning exits in the layer framework. To settle the root it remains necessary to force entry into winning certificates against all legal opposing actions, or to supply a different continuation for branches outside their domains.

[Mathlib proof](12-protected-path.lean) · [Lean output](12-protected-path.log) · [Board checker and full move histories](12-verify-protected-path.py) · [Board check output](12-protected-path-check.json)
