# The first wall cutting the central file

From the standard two-player empty 9×9 opening with ten reserves each, B has a strategy that wins against every A strategy whose wall placements keep all eight vertical edges in file e open. B uses pawn moves and vertical walls, and reaches row 1 by half-turn 36.

The result includes A placing any number of legal horizontal walls whose slots are outside columns d and e. In the unrestricted game this B policy forces A to cut the central file before B wins, or to let B win. The first cutting wall must be H(d,y) or H(e,y) at some row gap y.

## Legality of a vertical reply

After any A wall under consideration, at most 19 walls are in place. File e is vertically open. Allocate each wall to the left side a–e or the right side e–i, according to the column boundary of its slot. Each side has four boundaries and eight vertical-wall slots per boundary. Horizontal walls whose slots have boundary d–e or e–f are excluded because those walls would cut e. Consequently every horizontal wall within a side has both of its affected files strictly within that side away from e.

If A is in file e, it is enough to find any compatible vertical wall. If A is off file e, first search on the opposite side of e from A. Every geometrically compatible vertical wall there is legal. B retains the e-file path. For A, either its current static route stays on its own side or the route first reaches e before leaving that side. In the latter case the rest of the route may be replaced by a walk along e.

For a fixed column boundary, one vertical wall forbids at most three geometrical slots for further vertical walls, and one horizontal wall forbids at most one. Walls anchored at other boundaries impose no geometrical exclusion for a vertical wall on the chosen boundary. To make all eight slots incompatible requires at least three existing walls anchored there. Exhausting an entire side therefore requires twelve existing walls. This also proves availability of a geometrical placement when A is in e.

Suppose the opposite side is geometrically full. A's side then has at most seven walls. The two-file-strip calculation below guarantees a geometrically compatible vertical placement in A's side which preserves every connected component of the current static graph. It is legal for both pawns. Thus B can always reply with a vertical wall. B has a wall in reserve because A's count exceeds B's by one immediately after each such A placement.

## Two-file strips

Fix a boundary within A's side and consider the two files adjacent to it. Split their nine rows into maximal intervals along which both files' vertical edges are open. Each interval is a strip of two uninterrupted vertical paths. An existing vertical wall on the boundary closes two consecutive cross-edges between the paths. A horizontal wall centered on the boundary can split the strip and forbids the crossing vertical placement at that gap. A horizontal wall centered on a neighboring boundary can split the strip by cutting one of its files.

A candidate V deletes the open cross-edges in two consecutive rows. It is geometrically compatible provided its two affected rows are uncovered by existing V walls on that boundary and no H crosses its slot. If each strip that contains a deleted cross-edge retains at least one cross-edge, the endpoints of every deleted edge can still be joined within the strip. The deletion then preserves all connected components of the full graph.

The checker enumerates the local data as finite masks. The V start mask has eight bits with adjacent starts excluded. The gap mask has eight bits for gaps with one or both files cut. The crossing mask is a subset of the gap mask, disjoint from the V start mask. These masks overapproximate geometrically realizable layouts. The test compares the strips of the candidate's two rows to the strips of all remaining cross-edges. The results for failure of this test are stored as a list of minimal triples. The triple entries count V walls centered on the boundary, H walls centered on it, and non-crossing split gaps caused by H walls on adjacent boundaries.

For a side with h horizontal walls, distribute the h anchors over the three boundaries away from e. At each of its four boundaries the centered count is the anchor count there. The number of non-crossing split gaps is bounded by the sum of the two adjacent anchor counts. Find the smallest V count compatible with failure in the local triple table, and sum these lower bounds across the four boundaries. Minimize the sum over the anchor distributions. The resulting lower bounds are

| h | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| V placements needed for all four boundaries to fail the strip test | 12 | 11 | 9 | 6 | 4 | 3 | 2 | 1 |

Each column has total h plus its V bound at least eight. This proves the required availability with at most seven walls. An H wall from the opposite side has no effect on these strip data because the e-file stays vertically open.

## Pawn rounds

With B pairing each A wall, the effective pawn sequence starts with A and alternates. B's strategy is the Stage 15 center-file race. B makes only forward e-file moves or the final jump. If A occupies e1 with both lateral edges removed, B retreats once from e2 to e3 and finishes after A's forced ordinary move from e1 to e2.

In Stage 15 the proof about progress and checkerboard color uses the open vertical edges on file e, the two lateral edges at e1, and the standard jumps. Other vertical edges can be closed here. Each ordinary A move still reverses color. When A tries to jump vertically over B, its straight continuation uses e. Missing vertical edges on other files remove some ordinary or sideways landing options. The relaxed checker of Stage 15 includes every legal A pawn move in the present geometry. The strategy wins by the eighth pawn round and at most ten intervening wall pairs.

The result reduces the required continuations for this particular B policy to histories through a first center-file closure. Those histories include different pawn locations and earlier off-center walls. Proving a B root win by this policy requires a winning continuation for every such closure that can be reached.

[Vertical-wall race proof](15-vertical-wall-strategy.md) · [Pawn-round audit](15-vertical-policy-check.json) · [Strip verifier](16-strip-wait-audit.py) · [Strip verifier output](16-strip-wait-check.json)
