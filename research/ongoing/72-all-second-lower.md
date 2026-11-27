# All second lower replies after V(h,2)

Follow the exact Stage 56 history through half-turn 18, then A H(b,2), B H(b,8) or V(c,7) through V(f,7), A H(f,2), B V(h,2). It is A's turn after half-turn 22, with A at g7, B at d3, and seven A walls left. Use the induced strip on rows 7–9 after H(b,8), and rows 6–9 after any of the four vertical replies.

**Theorem.** From each of these five exact standard-reachable positions, A wins by half-turn 43 if all subsequent B walls preserve the indicated strip. A uses V(a,3) and at most two further walls. There are no conditions on the geometry or route legality of B walls beyond the actual rules and strip preservation. All B pawn moves are allowed.

## Preparation and sprint

Play V(a,3) on half-turn 23. At half-turn 24, the certificate branches on every legal B pawn move and every legal strip-preserving B wall. Depending on that reply, A sprints immediately, plays one last wall before the sprint, or plays a preparation wall, branches once more on the exact B reply, and then uses at most one last wall before sprinting. The first and intermediate reply generators check the row gap before B acts, so the exact legal pawn moves at those nodes are ordinary open neighbors. Every wall is checked for geometric compatibility and both static routes on the actual layout.

After A's last preparation wall, all ordinary B moves are checked and a stay represents any B wall. There is no subsequent A wall whose legality could depend on the wall represented by a stay. A then follows a pawn-only certificate of at most eight A actions. The reply sets in this sprint include every ordinary B move, stay, and open two-edge nonbacktracking jump through A, even when straight-jump priority would suppress a diagonal. This contains every actual rule-legal B reply, including after more strip-preserving deletions.

The reference sprint layout is sometimes shared by several actual branches. The verifier checks that actual deletions contain the reference deletions and that the additional deletions preserve the strip. That guarantees that a recorded A sprint move within the strip remains legal. A two-edge jump starting and landing inside the strip cannot go through a square below the strip: that square has at most one neighbor in the strip. Hence all edges traversed by an A jump are preserved. A blocked straight continuation, when needed to permit a diagonal, remains blocked under edge deletion.

Each sprint record supplies an A move that either reaches row 9 or reduces a positive action counter. The verifier checks all model replies to each nonwinning move and excludes B's goal on those replies. A cannot be forced to exceed the stated count. The first sprint action is on half-turn 25, 27, or 29, so the maximum finish is half-turn 43.

## Reproducible certificate

The replay reads the saved strategy without using the generator. It regenerates the full legal reply sets, checks every selected preparation wall on each exact layout, and verifies all reachable sprint records. It uses the same pawn and wall rules as the replay of the Stage 56 standard-opening history.

| Audit item | Count |
|---|---:|
| Initial upper layouts | 5 |
| Pawn / strip-preserving wall replies to V(a,3) | 15 / 286 |
| Immediate sprint / one more A wall / at most two more A walls | 35 / 246 / 20 |
| Exact intermediate B replies in the two-wall branches | 1,133 |
| Projected sprint models | 326 |
| Sprint records visited | 111,904 |

This replaces the later augmentation premise of Stage 69 throughout its exact V(h,2) entry, including the Stage 71 subcase. It does not handle a later B wall changing the strip, or a different half-turn 22 reply in place of V(h,2).

[Stage 69](69-nonterminal-region.md) · [Checker](72-verify-all-second-lower.py) · [Certificate](72-all-second-lower-certificate.json) · [Replay totals](72-all-second-lower-check.json)
