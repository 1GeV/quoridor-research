# A distance certificate for pawn races with asymmetric walls

Consider a legal nonterminal position on a fixed standard board. A has no walls. B aims for row 1 and uses pawn moves exclusively. A aims for row 9. Let d₁ and d₉ be the distances in the static board graph to the indicated goal rows. Assign infinite distance to vertices having no route. Let N(b) be the open static neighbors of b.

**Theorem.** Let Q be a set of possible B cells outside row 1, all having finite d₁. Suppose each b in Q satisfies the following two tests.

1. Every z in N(b) has d₉(z)>d₁(b).
2. Some q in N(b) has d₁(q)=d₁(b)−1 and row(q)≤row(b). It belongs to Q or row 1. When q is occupied by A, there is a legal jump over q from b ending in Q or row 1, of row at most row(b), or else q is a degree-one vertex in row 1.

At the start of any A turn with B at b in Q and d₁(b)<d₉(a), B has a forced win within 5(d₁(b)+row(b))+2 of its own turns. The wall layout and the sets can be asymmetric.

## Proof

Maintain the stated strict inequality at the start of A turns. An ordinary A step decreases d₉ by at most one. A cannot win by stepping because d₁(b) is positive. Any A jump lands in N(b) and therefore satisfies the strict inequality and leaves A away from row 9. On B's turn take q if vacant. This decreases d₁ by one and retains the strict inequality. If q is occupied by A, test 1 applied to q already gives the strict inequality. The legal jump in test 2 lands one open edge from q and hence at d₁ at most d₁(q)+1=d₁(b). Thus it retains the inequality. These transitions either win or keep B in Q.

For the exceptional case of test 2, q is a degree-one goal vertex occupied by A. The only edge at q is qb and b is in row 2. Each horizontal edge at q is closed by a vertical wall which necessarily closes the corresponding edge at b. This uses the standard two-cell extent of walls and the boundary at row 1. Since A must have a static path from q to row 9, the edge from b straight inward to row 3 is open. B retreats to that row-3 cell. A and B are two rows apart. With no wall or pass available, A's only move is q to b. B then jumps straight to q and wins on its next turn.

For every nonexceptional B turn use the potential d₁(b)+row(b). A normal move decreases it. A jump can leave it unchanged only if the jump lands in the same row and gives no decrease in d₁. The nonincreasing row requirement on the approach makes such a jump horizontal and straight. After that jump A occupies the intervening square. For the next B turn also to be such a jump, A has to move onto the horizontal neighbor of B on the other side. Consequently consecutive unchanged-potential jumps travel in the same direction by two files each. There can be at most four in a run. Each block of five B turns thus either contains a strict decrease, contains a win, or enters the exceptional final maneuver. The nonnegative potential and the two-turn maneuver give the bound.

## Static computation of Q

Compute both distance functions by breadth-first search. Begin with all finite-d₁ nongoal cells satisfying test 1. Repeatedly delete any cell failing test 2 relative to the current set. Test 2 is monotone in Q. A removed cell cannot belong to any set satisfying both tests, by induction over removal rounds. The final set is the largest one satisfying the stated tests. This only inspects static neighbors and one local move with a specified contact pawn. The subsequent winning proof covers all A plays, including cycles, and requires no enumeration of ordered pawn pairs.

For the pure horizontal symmetric pivot, Stage 22 verifies the distance margin for B below row 5 through vertical monotonicity of distances and reflection. Its choices stay below row 5. Stage 26 illustrates why that distance margin can fail when vertical walls disconnect horizontal rows. The initial B distance is six while the initial A distance is five.

The certificate is sufficient. If a root or exit fails the tests, its outcome awaits separate analysis.

[Purely horizontal pivot proof](22-zero-reserve-horizontal-pivot.md) · [Counterexample to the full reflection prefix](26-trapped-mirror-counterexample.md)
