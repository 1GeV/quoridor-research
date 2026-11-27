# East-approach repair after H(h,3)

Use the Stage 56 history through half-turn 18 and A's H(b,2) on half-turn 19. On half-turn 20, B plays H(b,8) or V(c,7) through V(f,7). The next four plays are A H(f,2), B V(h,2), A V(a,3), B H(h,3). A is on g7, B on d3, and it is A's turn after half-turn 24. Use rows 7–9 in the H(b,8) case and rows 6–9 for the four vertical walls.

**Theorem.** In all five positions A wins by half-turn 43 if B's subsequent walls preserve the induced graph on the indicated strip. This requires no compatibility or augmented-route condition on B's later walls. A uses at most two more walls.

A first places H(h,1). Choose the next action from B's half-turn 26 reply:

| B reply | A continuation |
|---|---|
| Pawn to c3 or d4 | Sprint immediately |
| V(g,1) or V(g,2) | Sprint immediately |
| H(a,4) | Play H(f,1), then sprint |
| Pawn to e3 or any other legal strip-preserving wall | Play V(g,1), then sprint |

The verifier replays the prefix, checks H(h,1), enumerates every B reply of the allowed type, and checks each prescribed A placement for exact legality. There are 15 pawn replies and 266 wall replies, counting the five layouts separately. For 251 of those wall replies, the V(g,1) sprint can share a single model within its layout. The model omits B's half-turn 26 wall and contains V(g,1). Thus the sprint model retains every edge in the strip and is an ordinary supergraph of the actual layout. To cover B's reply on half-turn 28, enumerate the ordinary moves and stays from d3, and separately from e3 for the case where B moved there rather than placing a wall. The row gap excludes B jumping on that reply. The fallback after H(a,4) uses an exact model through A's H(f,1) and the same ordinary-move-and-stay test for B's reply.

In every sprint the verifier checks a strategy of at most eight A actions. Each designated A move lies in the strip and remains legal after deletions outside it, including moves that use a diagonal jump with a blocked straight continuation. B is allowed ordinary moves not landing on A, all two-edge nonbacktracking jumps via A in the model, and a stay. This overapproximates all actual B replies when B makes its later walls outside the tracked edge set. The verifier checks all successors in this larger reply set, rejects a B goal, and requires a strictly decreasing turn counter before A's goal. These checks need no distance-race scalar bound.

The replay reads the saved table, without calling the generator, and checks 8,838 sprint nodes across 25 models. It verifies both route conditions on each A placement, even where the Stage 69 augmentation would fail. The latest sprint starts on half-turn 29 and needs at most eight A turns, yielding half-turn 43.

This closes the lower-wall obligation only after the specified second lower reply H(h,3). It does not cover another half-turn 24 reply in its place, subsequent strip-changing walls, or the full-stock outcome of any of the five initial positions.

[Stage 69](../ongoing69-nonterminal-region.md) · [Checker](../ongoing71-verify-east-approach.py) · [Certificate](../ongoing71-east-approach-certificate.json) · [Replay totals](../ongoing71-east-approach-check.json)
