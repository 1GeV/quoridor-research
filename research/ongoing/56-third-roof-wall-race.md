# The third horizontal roof wall leaves a six-step race

Consider the exact gap-2 seed in Stage 47. Use the following legal continuation.

| Half-turn | Move |
|---|---|
| 12 | B steps to d3 |
| 13 | A steps to e7 |
| 14 | B places H(d,8) |
| 15 | A steps to f7 |
| 16 | B places H(f,8) |
| 17 | A steps to g7 |
| 18 | B places H(h,8) |

A is on g7, B is on d3, and the lower wall is H(d,2). The three upper walls close precisely the crossings from row 8 to row 9 on files d through i. All other edges in rows 6 through 9 are open. A has nine walls and B has seven.

**Theorem.** From this state A can win by half-turn 37 or induce a further B wall by half-turn 36. The stated A policy uses at most four lower walls. The pawn sprint that completes the policy admits arbitrary further B walls that preserve the edges within rows 7 through 9.

## A six-step sprint with pawn contact

Suppose A is on g7 to move, B is at ordinary distance at least six from row 1, and the induced graph on rows 7 through 9 is the one specified above. A wins within six A actions if this induced graph stays fixed.

A steps to g8, then goes west along row 8 until reaching c8 or a file farther west, and takes a final step to row 9. The length is six when there is no pawn interference. If B occupies g8, the north straight jump is unavailable because g8–g9 is closed. A can land on f8 by a diagonal jump through g8, which shortens the route. If B occupies the next westward cell on row 8, A jumps over it toward the west. At the time of this jump A is in file d or farther east, so the western landing exists. Every horizontal edge in row 8 is open. If B occupies the goal neighbor north of A in files a, b or c, straight landing beyond the board is unavailable. An adjacent row-9 goal cell is reachable by a diagonal jump, even at the board boundary. These replies preserve or shorten the six-action bound.

A is on row 8 throughout the B replies in the sprint. Every B jump through A lands at row at least seven. If B ever jumps, reaching row 1 afterwards takes at least six further B actions. Each move from below row 7 reduces its row by at most one, and a subsequent jump again lands at row at least seven. B has at most five actions before A finishes. If B makes only ordinary moves and wall placements, its ordinary distance lower bound of six precludes a finish in those five replies. Wall placements which preserve the upper graph cannot shorten its ordinary path.

## Preparation from d3

A keeps its pawn on g7 until the start of an A turn when B's ordinary goal distance is at least six. It then starts the sprint. Until then A uses the following table, indexed by B's successive destinations. Its first placement is H(b,2). A further B wall reaches the wall alternative in the theorem.

| Earlier B destinations | A wall if B's distance is below six |
|---|---|
| none | H(b,2) |
| c3 | V(a,3) |
| d4 or e3 | H(f,2) |
| c3, d3 | H(f,2) |
| d4, c4 or d4, d3 or e3, d3 | V(a,3) |
| e3, f3 | H(h,2) |
| c3, d3, e3 or d4, d3, e3 or e3, d3, e3 | H(h,2) |

Every placement preserves the specified upper graph. The lower crossings remain on at least file a. When V(a,3) is placed, B can approach that file above its two closed lateral edges. At each preparation reply, the B pawn before moving is at least two rows below A. This rules out a jump during preparation.

The checker replays the standard opening and the three roof placements. It verifies that each table wall is legal under both static route constraints, regenerates every legal B pawn reply, and checks ordinary distance on each resulting board. It checks twelve wall decisions, 27 terminal preparation histories and 640 pawn configurations for the sprint. The lowest terminal distance is six and at most four preparation moves occur. The preparation and six-action sprint consume at most ten A turns after half-turn 18, giving half-turn 37. A further B wall during that interval occurs by half-turn 36.

The theorem addresses this specific third upper wall and position. The six-step sprint lemma also applies to histories reaching the same upper graph with an earlier distance margin.

[Stage 50](50-second-wall-recovery.md) · [Stage 55](55-third-wall-forcing.md) · [Checker](56-verify-third-roof-wall-race.py) · [Output](56-third-roof-wall-race-check.json)

