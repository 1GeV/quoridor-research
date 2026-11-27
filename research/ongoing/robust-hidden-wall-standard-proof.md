# A standard-reachable win using a wall after hidden defenses

The standard initial inventories are (10,10). A replayed 33-half-turn prefix reaches A on e6 and B on d3, with B to move and reserves (6,1). A forces a win within eight half-turns from this position. The prefix contains cooperative play. The value of the standard initial position remains open.

## Wall legality across represented boards

The finite-horizon footprint includes all entry-open edges that can be inspected along relaxed traces. Walls deleting no footprint edge can be grouped into a single defense without changing pawn-move or jump legality. Lean proves this pawn-tree result, including the test that gives straight jumps priority over diagonals. [Lean proof](PawnWallEnvelope.lean)

After an omitted defender wall, take every hidden slot that remains compatible with the known walls. Use a graph obtained by deleting the edges of all those slots at once. This graph is a subgraph of every represented concrete board. A candidate attacker wall must be compatible with all those slots. A check then accepts either surviving goal paths for both pawns in that common graph, or a surviving detour for each edge deleted by the candidate. In the latter case every former path can replace the deleted edges by detours. Lean verifies both reachability arguments. Placement geometry and inventories are checked by the replay tools. [Lean proof](RobustWallRoutes.lean)

## Verification

The projected proof covers 2,484 states and 21 hidden-pass transitions. At the policy node A=e7, B=d2 after a hidden pass, A plays H(d,1). A separate concrete replay enumerates all legal defender responses on their actual layouts. It checks 2,608 states, 6,043 transitions, 105 actual hidden-wall replies, and five concrete instances of the attacker placing the wall after a hidden reply. Every path reaches A's goal within the bound. The conservative solver, which disables attacker walls after a hidden pass, returned a bounded non-win on this fixture at the same horizon. [Exact prefix](frontier-robust-hidden-wall-standard-case.json) · [Policy](frontier-robust-hidden-wall-standard-robust.json) · [Full-rule replay](frontier-robust-hidden-wall-standard-concrete-verification.json)

Both the pessimistic-graph method and an alternative with exact hidden-layout sets were tried on the six known V(c,8) wall-cut descendants at horizon 17. All six remained open in both runs. The pessimistic-graph run capped at 50,000 nodes or 250,000 layouts per case. The exact-set run capped at 12,000 nodes or 200,000 wall-legality tests per case and also replayed two previously proved short wins. The two methods used different caps. [Pessimistic-graph results](frontier-adaptive-wall-envelope-attacker-vc8-six-robust-50k.json) · [Exact-set run](frontier-exact-belief-roof-comparison-result.json)
