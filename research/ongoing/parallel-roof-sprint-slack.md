# Spending the defender's wall turns on sprint recovery

Use the third-roof layout from Stage 56, including A's later wall H(b,2). Consider the start of a sprint with A at g7, B at ordinary distance at least six from row 1, and the induced graph on rows 7–9 unchanged from that layout. The initial condition allows lower walls added during preparation. Those walls can remove edges outside the strip, and later placements may remove more of those edges.

A geometric corridor guarantees a win within six A moves while admitting any number of upper-graph changes from a list of 23 placements. A separate adaptive policy tolerates one upper-graph change from a list of 25 placements and wins within seven A moves. Both policies start with B below row 7, as occurs on entry from the Stage 56, 57 and 60 preparations. B can also make arbitrary legal placements preserving the strip.

## A six-move corridor

Assume that further walls preserve the four horizontal edges from c8 to g8, the north edges b8–b9 and c8–c9, and the row-9 edge c9–d9. Of the 31 geometrically compatible wall placements that change the upper graph, 23 preserve all seven edges. This criterion is closed under adding walls. It applies to every legal placement sequence drawn from the set.

A enters g8 on the first action while B is below row 7, then heads west along row 8. If B occupies the square one file west, A jumps west when the landing edge is open. The western landing edge is guaranteed until the attempted jump through c8. If that jump is blocked, A goes diagonally from d8 through c8 to the goal at c9. If A reaches c8 and B occupies c9, A goes diagonally to d9.

A can also reach b8 by jumping over B on c8. The jump requires the c8–b8 edge. If B occupies b9 on the next A turn, B has just moved from c8, so the c8–b8 edge is still open. Every wall that deletes c9–b9 also deletes c8–b8. Hence c9–b9 is open and A wins diagonally through b9. If B is elsewhere, A steps directly to b9. The rank is five at g8, decreases on every westward action and is one at either b8 or c8. A therefore wins within six actions from g7. The defender receives at most five replies and needs at least six pawn actions by the race bound below.

## The race bound

Begin with a budget of six A moves. Reduce the budget by one upon each A move and add one only after a B wall changes the induced graph. A continuation which still has a positive budget after a B reply has used at most five A moves in excess of those B wall turns. Therefore B has used at most five pawn actions. With only ordinary moves, B needs at least six by initial distance and edge deletion. If B jumps, consider the last jump before its proposed finish. The jump lands on or above row 6 because A stays in rows 7–9. That jump and the ordinary moves from its landing cell require at least six B pawn actions. Lean verifies the arithmetic for both cases.

## Finite strategies

For a known upper graph, the checker first ranks positions by their maximum distance to win under arbitrary defender occupancy. It also computes a tighter decision with B's actual pawn cell and a set containing every possible B reply. It allows B to stay, representing a wall that preserves the strip. It includes ordinary moves and jumps along projected open edges. A diagonal through A may also be possible when a lower wall can delete the straight continuation, so the projected model includes it. Every A move used in the proof is valid in all actual layouts described by the projection.

The adaptive search asks whether A can move so that every ordinary projected reply preserves a winning continuation and every listed upper-wall reply permits recovery. Ordinary and stay replies decrease the budget. A graph-changing wall leaves the budget unchanged from the preceding A turn and switches to the fixed upper-graph solver. The upper-wall list was selected by a deterministic greedy search. A larger set or a different strategy remains possible.

| Audit | Verified | Total |
|---|---:|---:|
| First upper attack after a move on the original sprint, arbitrary initial B row | 399 | 434 wall and checkpoint pairs |
| Same fixed sprint, B starts in rows 2–6 | 251 | 279 wall and checkpoint pairs |
| One adaptive strategy, up to one upper attack from a listed set | 25 | 31 wall placements |
| Six-move corridor, arbitrary repetitions of graph changes from a listed set | 23 | 31 wall placements |

The Python check compared the pawn projections with the full-board rules in 50,176 configurations, including additional walls that preserve the upper graph. It checked the corridor rank in 959 local pawn configurations. The full third-roof position still requires a policy for arbitrary later changes during preparation and for the uncovered sprint attacks.

## A reachable limit of the six-distance criterion

After the Stage 56 prefix, let B answer the preparation walls H(b,2), H(f,2) and V(a,3) with d4, c4 and c5. This leaves A at g7 to move after half-turn 24. B's ordinary goal distance is six, so the original preparation would begin sprinting. After any first A pawn move, B can legally play H(b,8). B then follows c5–b5–a5–a4–a3–a2–a1. The checker enumerates every subsequent A pawn move anywhere on the board. B's route remains legal at each step and A never reaches row 9 before B finishes on half-turn 38. For this reachable position, starting a pawn-only sprint at distance six loses to a concrete wall-and-race line. This leaves further A wall preparation and wall replies during recovery as possible continuations.

After A moves to g8 and B plays H(b,8), the wall V(a,5) delays B and enables a projected sprint in rows 7–9. The replay covers every pawn reply and later strip-preserving wall and verifies the finish by half-turn 41. The same repair works against V(c,8) and V(e,8). Against H(a,8), V(b,5) gives a finish by half-turn 45, using rows 6–9. These four cases use exact pawn squares and wall layouts. Four other walls outside the corridor criterion still need continuations at this sprint checkpoint. [Repair checker](parallel-roof-sprint-wall-repair.py) · [Replayable repair strategies](parallel-roof-sprint-wall-repair-check.json)

[Checker](parallel-roof-sprint-slack.py) · [Results and wall lists](parallel-roof-sprint-slack-check.json) · [Lean proof](parallel-roof-sprint-slack.lean) · [Lean output](parallel-roof-sprint-slack.log)
