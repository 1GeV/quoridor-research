# A legal roof attack can force its own recovery corridor

**Unrestricted local theorem.** On the exact standard-opening history in the table below, A wins by half-turn 41, using only ordinary pawn steps. B may make **any legal move on every reply**, up to its actual six remaining walls. The four-action bound is sharp among pawn-only A strategies at this position. The position is reachable, not forced from the root by the argument.

| Half-turns | A | B |
|---|---|---|
| 1–18 | [Exact Stage 56 prefix](56-third-roof-wall-race.md) | same prefix |
| 19–20 | H(b,2) | d4 |
| 21–22 | H(f,2) | d3 |
| 23–24 | V(a,3) | e3 |
| 25–26 | H(h,2) | f3 |
| 27–28 | g8 | g3 |
| 29–30 | f8 | h3 |
| 31–32 | e8 | h4 |
| 33–34 | d8 | H(a,7) |

A is at d8, B at h4, with stocks (5,6). A steps to c8. If B does not then place H(b,8), A steps directly to c9: H(c,8), the only other wall that deletes c8–c9, is incompatible with the roof's H(d,8).

If B plays H(b,8), A follows c8–b8–a8–a9. In the graph immediately after that cut, each edge of this suffix separates its low-side starting vertex from the entire goal row: the respective components with that edge removed contain 70, 71 and 72 cells. Therefore no legal later placement can remove the next edge when A is at its low-side endpoint. This follows just from the route constraint and the fact that extra deletions cannot create paths; it does not assume that every future wall stays below the strip. H(a,7) is essential to this particular certificate: it cuts the two entries from row 7 into the a8–b8 pocket. Without it, there is a route into that pocket bypassing c8–b8.

B is at h4 at the start. Before each of B's first three replies, its row is at most 6, as follows inductively because A is always on row 8. Thus B cannot jump; after those replies its row is at most 7. It cannot occupy any intended A target. Its ordinary distance to row 1 is initially 12, and deletions do not shorten that distance, so it cannot win before A's fourth turn. A finishes on half-turn 37 unless B plays H(b,8) on 36, in which case the finish is by 41.

**Sharpness for pawn-only A.** B can legally answer each first A pawn action with H(b,8). The possible first destinations are c8, d7, e8; their ordinary distances to row 9 after the attack are 3, 5 and 5 respectively. The initial Manhattan separation is eight. With the first B reply spent on a wall, there is no pawn contact during the first three A turns: before any such turn at most four prior pawn steps could have closed the gap, and the same bound suffices before the intervening B pawn reply. Thus no two remaining A pawn actions can finish. B can take h4–h3 on its second reply. This does not rule out a faster strategy that uses a wall.

**Reusable bottleneck test.** For a reference edge-deletion graph, let an open edge separate its designated tail from the full goal set when removed. In any later subgraph with the pawn on that tail and a remaining static goal route, the edge must still be open. If each forward edge of an ordinary suffix passes that test, later legal wall placements cannot cut the currently required step. A separate pawn contact and timing proof is required. The test is made after the cut that funnels the route, not just at the earlier parent position.

[Small replay](75-verify-funneling-wall.py) · [Verified values](75-funneling-wall-check.json) · [Bounded exploratory reduction](75-visible-wall-envelope-probe.py)

