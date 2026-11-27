# Stage 80 — Repair the c8 route after the cut

Replay the first 33 half-turns of [Stage 75](75-funneling-wall.md). A has just played d8. B is at h4 to move, and the wall stocks are (5,7). The checker reconstructs all 106 legal B replies. A has an unrestricted winning continuation after 99 of them.

| Bound after B's reply (half-turns) | Reply count |
|---:|---:|
| 3 | 2 |
| 7 | 1 |
| 9 | 96 |

For these 99 entries, A steps to c8. A takes any immediate finish on the following turn. If B stops that finish with H(b,8), the checker verifies c8–b8–a8–a9, either immediately or after A puts H(a,7) on the board. The repair removes the entries from row 7 into the a8–b8 pocket. In the repaired reference graph, deleting any edge of the suffix disconnects its tail from row 9. Subsequent walls only delete edges. While A stands at a tail, the route rule therefore forbids any deletion of its next edge. The checker measures distances from B in the same graph to exclude contact, occupation of the next square, and a B finish before A's final step. It includes the extra B turn after the repair wall. The 96 nine-half-turn entries include all four B pawn replies.

The first successful Stage 75 witness relied on B placing H(a,7). The reactive placement makes the same route available on a much larger part of the frontier. The seven replies left open by this strategy are H(b,7), H(b,8), V(a,7), V(a,8), V(b,7), V(c,7), and V(c,8). The outcome at the d8 predecessor and at the standard opening remains open.

[Checker](80-verify-roof-wall-repair.py) · [All reply outcomes](80-roof-wall-repair-check.json)

