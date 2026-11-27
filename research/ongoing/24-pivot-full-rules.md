# Full-rule outcome of the Stage 23 pivot

Consider the standard-reachable 18-wall layout in Stage 23 with A on e5, B on e4, A to move, and one wall per side. Use all the legal wall and pawn actions in the standard rules.

**Theorem.** B forces victory within 20 half-turns of this pivot. If A's first move is e6, B's unique winning reply is the pawn step to d4. This reply allows B to force a win within 17 half-turns counting from its turn at (e6,e4,B). Each of the other two pawn replies and each of the 68 legal wall replies allows A to force a win within 17 further half-turns. The times are upper bounds for the verified policies.

## Proof by rank certificates

An entry records the pawn cells, player to move, additional walls, remaining stock, a rank in natural pairs, and (at the winner's nodes) a chosen action. Start from each specified root. At a winner's turn keep the chosen action and verify legality. At the other turn regenerate and retain every legal action. Every nonterminal successor reached this way must occur in the table with a strictly smaller lexicographic rank. Every terminal successor must favor the designated winner. A natural pair cannot decrease infinitely, and from every nonterminal state there is a successor under this policy. These checks prove the claim for each root. The maximum length is computed as the height of the checked acyclic graph.

The independent verifier regenerates the full legal action sets using a Python rule implementation, while the generator uses a separate JavaScript implementation. Pawn moves use straight-jump priority and permit diagonals when the straight continuation is blocked by a wall or the board edge. Wall legality separately checks geometric compatibility and connectivity to each pawn's target row, ignoring occupancy.

| Certificate roots | Policy winner | Nonterminal records | Edges |
|---|---|---:|---:|
| (e5,e4,A) | B | 46,974 | 95,761 |
| (e6,e4,B), choosing d4 | B | 6,791 | 13,740 |
| All 70 other successors of (e6,e4,B) | A | 21,205 | 45,004 |

The verifier checks that the 70 roots exhaust the legal replies other than d4. It also replays the 30-half-turn opening prefix with standard stocks. The bounded generator solves 2,208 zero-reserve layouts and 136 one-reserve layers before solving the two-reserve layer. The verifier only needs the stored ranks and moves.

This certifies one reflection exit with reserves (1,1). The universal question over all layouts and reserves at reachable exits remains open.

[Exact layout and prefix](23-post-pivot-reflection.md) · [Certificate](24-pivot-certificate.json) · [Independent verifier](24-verify-pivot.py) · [Output](24-pivot-verification.json)
