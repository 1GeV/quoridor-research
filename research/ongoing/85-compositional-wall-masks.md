# Stage 85 — Wall masks closed under repeated placements

For the standard two-pawn 9×9 rules, a verified pawn-or-pass win policy can absorb a sequence of real defender walls. At each hidden wall turn, test the placement against the remaining policy on the original board. The test preserves A's chosen destination and requires that B gain no pawn destination outside the verified policy. The tests remain sound under the union of all previously hidden footprints. Applied to six reachable positions on the V(c,8) line, this leaves 4–18 legal wall replies outside the test at the first B turn.

## Wall union theorem

Write $D$ for the set of closed cell edges on a fixed board and $F_w$ for the two edges removed by wall $w$. Fix the pawn pair, player to move, and destination. An ordinary step has one required open edge. A straight jump has two. A diagonal jump has two required open edges and, when the straight landing is on the board, one required closed edge from the other pawn to that landing. At a boundary, the diagonal has no required closed edge. Each possible destination has exactly one template. Steps have Manhattan length one, straight jumps have displacement of two along an axis, and diagonals have displacement of one along each axis. For either jump the unique opponent square fixes the entry edge and jumping direction.

1. A legal selected destination on $D$ that stays legal on every $D \cup F_w$ stays legal on $D \cup \bigcup_w F_w$. The required open edges belong to none of the footprints. A required closed edge already belongs to $D$.
2. A destination legal on the full union is legal on $D$ or on $D \cup F_w$ for at least one wall $w$ in the union. Its required open edges survive every subset of the union. If the move needs a closed edge outside $D$, one wall in the union supplies that edge. This also proves that checking for newly enabled destinations one placement at a time is enough.

These statements permit arbitrary edge-deletion families and do not depend on wall geometry, stocks, intersections, or the two-route rule. Those restrictions determine which sequences are actual play. The Lean proof formalizes the signed edge tests. The Python replay checks the board model and the concrete certificates.

## Pass certificate and suffix test

Use a positive integer rank on each nonterminal node of a fixed-board pawn-or-pass certificate. A chooses one pawn destination. Every B pawn destination and the virtual B pass are included. All nonterminal transitions lower rank and every terminal transition is an A win. A virtual pass keeps both pawns fixed and gives the turn to A.

For a prospective wall $w$ at a B node, take the virtual pass successor and all its certificate descendants. Check the following on $D \cup F_w$ at each descendant.

- At an A node the chosen destination is legal.
- At a B node every legal pawn destination is among the certificate's base pawn destinations.

Call the result the suffix mask at that B node. In actual play, use the certificate's policy while every B wall lies in the mask at the current projected B node. Each earlier wall has passed all future suffix checks on the continuation currently followed. All those checks use the original layout $D$, so the wall union theorem preserves the chosen A step and maps every real B pawn move to a certificate edge. A wall that passes the current suffix check maps to the virtual pass. This proves by induction on rank that A reaches row 9 within the root bound against all such legal continuations. The policy uses no A walls. A uniform mask is the intersection of the suffix masks for all B nodes and is a sufficient fixed set for the entire play. The masks are maximal for these local checks with the given policy and all virtual descendants. Other policies and move choices can have different masks.

## Replayed results

Each row begins on half-turn 41 with A at d6, B at g4, A to move, and reserves (4,4). The last B wall of the exact 40-action history labels the row. The checker replays these histories from the empty standard 9×9 board with ten walls per player. It independently derives the masks from edge requirements and checks the saved pawn or pass proof for all 2,484 positions, 3,751 B pawn replies, and 1,083 passes.

| Cut on half-turn 40 | A win bound in half-turns | Corrected root-envelope hidden slots | Uniform compatible slots | Safe first B walls under suffix mask | Outside first suffix mask |
|---|---:|---:|---:|---:|---:|
| H(c,5) | 17 | 14 | 80 | 79 / 89 | 10 |
| H(d,5) | 21 | 6 | 65 | 69 / 87 | 18 |
| V(c,4) | 19 | 14 | 80 | 78 / 85 | 7 |
| H(b,7) | 15 | 16 | 84 | 82 / 86 | 4 |
| H(c,7) | 13 | 16 | 83 | 81 / 87 | 6 |
| H(b,8) | 15 | 16 | 83 | 81 / 87 | 6 |

For H(d,5), 64 of the 87 legal walls at the first B turn lie in the uniform mask. The larger count 69 uses the suffix specific to that turn. The replay also lists the first replies outside each mask. Later legal B replies outside the current suffix require separate continuations. The two V(c,7)/V(c,8) positions at half-turn 35 and the standard opening remain open.

The earlier root-envelope verifier accidentally used the final visited pawn pair and the root turn when counting the root's hidden walls. Freezing the root pawn pair, turn, and layout gives the table above. The pawn and pass rank checks were independent of that calculation.

## Reachable diagonal counterexample

From the empty board replay `e2 d9 e3 d8 e4 c8 e5 d8 e6 c8 e7 d8 Hc8`. Compare the suffixes `Ha1 e8` and `Ve7 e8`, with B making the wall placement. Both reach A=e8, B=d8, B to move, with reserves (9,9). With H(a,1), B can jump straight to f8 and cannot jump diagonally to e9. With V(e,7), B can jump diagonally to e9 and cannot jump straight to f8. V(e,7) deletes the straight landing edge e8–f8 while leaving both traversed edges d8–e8 and e8–e9 open. A mask that checks only the edges of executed moves can miss this legal B reply.

[Lean lemmas](85-compositional-wall-masks.lean) · [Lean 4.32 replay](85-compositional-wall-masks-4.32.log) · [Independent checker](85-verify-compositional-wall-masks.py) · [Checked counts and exact diagonal history](85-wall-mask-verification.json) · [Six input certificates and histories](roof-vc8-hidden-wall-pass-certificates.json).
