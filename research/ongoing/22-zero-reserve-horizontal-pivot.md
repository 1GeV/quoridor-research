# All zero-reserve horizontal-reflection exits are B wins

Consider a legal nonterminal standard 9×9 position with only horizontal walls, invariant under (x,y)↦(x,10−y). Both reserves are zero. A is at (x,5) and aims for row 9. B is at (x,4) and aims for row 1. It is A's turn.

**Theorem.** B forces a win. If D is B's initial static distance to row 1, B wins within 5(D+4) of its own turns.

Distances below count open edges in the wall graph and ignore occupancy. The graph is connected by Stage 21. All horizontal edges are open.

## Distance inequalities

Write d₁ and d₉ for distance to rows 1 and 9. For a column x and rows i≤j, a shortest path from (x,j) to row 1 first reaches row i in some column u. Its prefix has at least j−i vertical steps and at least |x−u| horizontal steps. Starting from (x,i), one can instead walk along that row to (u,i) and follow the suffix. Hence

    d₁(x,j) ≥ d₁(x,i) + j−i.

Reflection gives d₉(x,y)=d₁(x,10−y). In particular d₉(x,5)≥d₁(x,4)+1, and every cell a on a row at most four has d₉(a)≥d₁(a)+2. If such a is adjacent to B at b, then d₁(b)≤d₁(a)+1, which yields d₁(b)<d₉(a).

A shortest path from b to row 1 has no upward step. An upward excursion before the first return to its departure row could be replaced by a horizontal walk, saving at least two steps. Take such a shortest path at each B turn.

## Response and invariant

B maintains a row of at most four and maintains d₁(b)<d₉(a) at the start of A turns. The inequalities above establish both conditions at the pivot.

A normal pawn move reduces d₉ by at most one. A cannot win by this move under the strict inequality because d₁(b) is positive. If A jumps over B, the landing cell is adjacent to B and in row at most five. A landing below row 5 therefore gives the strict inequality at once. A landing on row 5 must be directly above B on row 4, so the column inequality again gives d₁(b)<d₉(a). In either case A cannot win by jumping.

On B's turn, if the first cell of B's shortest path is vacant, B steps there. This reduces d₁ by one and restores strict inequality. It also keeps B on row at most four.

If A occupies that first cell, A is adjacent on row at most four. Thus the strict inequality already holds, and B needs a legal jump that does not increase d₁ or B's row.

- A straight jump, when available, has these properties. The landing cell is adjacent to A, whose cell has distance d₁(b)−1 to row 1.
- When the approach is vertical and a straight jump is blocked, B jumps sideways from A's row. There is a lateral edge, and it is open.
- When the approach is horizontal, the straight jump is blocked only at a side boundary. A occupies that boundary cell. The shortest path continuing from A's cell must take a downward edge next. Continuing to the left or right along the row would either leave the board or return to b, and the path never goes up. The downward edge is therefore available for a diagonal jump.

Every listed jump uses a landing cell adjacent to A along an open edge, so its d₁ is at most d₁(a)+1=d₁(b). The invariant follows.

## Finite termination

Both B's row and its d₁ are nonincreasing under the policy. If neither quantity decreases on a B turn, B has made a horizontal straight jump over A. Immediately afterward A is on the intervening cell of that jump. If the next B turn also leaves both quantities unchanged, A had to move onto a horizontal neighbor of B in that row. A cannot remain on the intervening cell because it has no pass. The new cell must be on B's other side. Thus consecutive such B jumps go in the same horizontal direction, each moving by two columns. At most four consecutive B turns can leave both quantities unchanged.

The sum of the two quantities begins at D+4, remains nonnegative, and falls by at least one on each other B turn. This proves the stated finite bound and ensures B eventually reaches row 1. A remains unable to win throughout.

## Application to the root reduction

This discharges every Stage 21 contact exit at which the players already spent all their walls on horizontal pairs. The proof allows arbitrary deviations and repeated contact after the pivot. The same distance invariant can be tested at positive inventories. An additional argument is required to preserve it when A places a new wall.

This validates the zero-inventory end of the horizontal-reflection strategy. To establish a standard-root safety certificate via this strategy, the remaining exits are the first A vertical placement and horizontal pivots with remaining reserves.

[Horizontal reflection prefix](21-horizontal-reflection.md)
