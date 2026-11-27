# Stage 88 — Seven-half-turn wall repairs at b7

Seven more Stage 86 positions admit unrestricted A wins. Each position has A at b7, B at b4, A to move, and four walls per player. A places the indicated wall, then follows the listed route against all legal B replies. Stage 87's explicit defenses establish that all seven win bounds are exact.

| Earlier branch wall | B's reply to b7 | A wall | Pawn route after the wall |
|---|---|---|---|
| Either V(c,7) or V(c,8) | H(b,7) | V(a,8) | b7–a7–a8–a9 |
| Either V(c,7) or V(c,8) | H(b,8) | H(b,7) | b7–a7–a8–a9 |
| Either V(c,7) or V(c,8) | V(a,8) | H(b,7) | b7–a7–a8–a9 |
| V(c,8) | H(a,8) | H(c,7) | b7–b8–c8–c9 |

## Proof and replay

Fix the reference board immediately after A repairs. Before each A step, project B's pawn into all possible squares reached by ordinary steps on this board or by stays. The checker checks that B is never adjacent to A at the start of a B turn in the projection, so no B pawn move can be a jump. It rules out a B goal move and occupation of the next A square. These checks remain valid after additional wall deletions.

At each B turn, for every projected pawn square the checker tests every wall compatible with the reference layout that could close a remaining route edge. It verifies that adding that wall to the reference layout would disconnect at least one pawn from its goal. If the candidate wall conflicts with the reference layout it is already illegal. If it disconnects a pawn, more deletions cannot make it legal. It follows inductively that all remaining route edges stay open and that every real B action is included in the next pawn projection. The route ends on row 9 on A's fourth action. The checker replays each input history from the standard opening, checks legality of the A repair, and verifies all requirements.

When H(b,7) and V(a,8) are both on the board, three geometric exclusions protect the west route. V(a,5) and V(a,8) overlap V(a,6) and V(a,7), respectively, protecting b7–a7. H(b,7) overlaps H(a,7), protecting a7–a8. V(a,8) crosses H(a,8), protecting a8–a9. When H(b,7) and H(b,8) are both present, V(a,7) is the only geometrically compatible route cutter. The replay confirms it cannot preserve B's route while it could affect the finish. For the east route, H(a,8) and H(d,8) jointly protect c8–c9. H(c,7) also constrains the routes that could survive a further attack. The checker records 11 remaining compatible wall tests for this east finish.

Stage 87 forbids any A win within five half-turns. A moves at half-turns 1, 3, 5, and 7 of this continuation, so the earliest forceable deadline is seven. Together the certificates now cover 90 of 92 replies in the V(c,7) history and 93 of 94 in the V(c,8) history. The outstanding positions are H(a,7) in both histories and H(a,8) in the V(c,7) history. Their five-half-turn defenses are explicit. Longer play remains open. One bounded follow-up with 6,000 nodes and 9,000 layouts reached its cap on all three.

[Checker](88-verify-b7-short-fixed-repair.py) · [Replayed policies and exact histories](88-b7-short-fixed-repair-replay.json) · [Bounded follow-up](89-b7-three-search.json).
