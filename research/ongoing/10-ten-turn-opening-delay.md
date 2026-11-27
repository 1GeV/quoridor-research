# Ten-turn delay at the standard opening

On the empty 9×9 board with A moving first and ten walls per player, B has a legal strategy that prevents A from reaching row 9 on any of A's first ten turns. The strategy covers all legal A actions. Consequently, a forced A victory from the standard root, if one exists, needs at least 21 half-turns in the worst case.

Use columns a–i and rows 1–9, with A starting at e1 and B at e9. A wall H(x,y) deletes the two vertical edges crossing from row y to row y+1 in column x and its successor. A wall V(x,y) deletes the two horizontal edges crossing from column x to its successor at rows y and y+1. Both pawns must retain static paths to their respective goal rows. The pawn rules include straight jumps and diagonal jumps when the straight continuation is blocked or out of bounds.

## B's strategy

B keeps its pawn at e9 by placing walls. Let B_j denote B's jth turn and k the number of walls A has placed when B acts.

1. On B_1 place H(d,5) if geometrically compatible. Otherwise place H(d,6). Write r for the row index of this wall.
2. On B_2, if k≤1, place H(f,r) if geometrically compatible. Otherwise place H(f,r+1).
3. On B_3, if k=0, place H(b,5).
4. On other turns through B_9, place any available vertical wall from the collection below whose five witness edges remain open. If none is available, choose arbitrary legal actions from then on.

Geometric compatibility excludes overlaps and crossings. Section 4 checks both geometric compatibility and path legality on the early turns. B has sufficient inventory for every placement in this strategy through B_9.

## 1. Vertical walls that preserve every connected component

For each boundary x between consecutive columns and each y in {1,4,7}, consider V(x,y). Its witness edges are the four vertical edges in the two columns between rows y and y+2, together with the horizontal edge crossing x at row y+2. If all five edges are open, each of the two edges the wall deletes can still be bypassed within this rectangle. Thus the wall preserves the static connected components whenever it is geometrically compatible. This suffices for legality regardless of the pawn positions.

There are 24 such walls with witnesses. Call one spoiled by a prior wall if geometric compatibility fails or a witness edge is missing. A previously used vertical wall from the collection spoils only itself. Its removed horizontal edges are at its own boundary and in the first two rows of its three-row band. A general vertical wall can spoil walls at only one boundary and at most two bands. A general horizontal wall occupies a single row gap. Its two consecutive columns touch at most three boundaries whose witnesses use that gap, including a possible crossing at its own slot. Hence any A wall spoils at most three choices.

The first three strategy bullets place at most three horizontal walls. The number of choices they spoil is at most min(3c,7) when c such walls have been placed. With three walls, all three are at gap 5 and together close columns b–g. Those six consecutive columns touch seven boundaries. With at most two walls the bound follows by counting the three possible choices spoiled by each.

If B first leaves the wall-placement strategy at B_j, then all j−1 previous B turns placed walls and exactly c of those placements were from the first three bullets. It follows that

    24 ≤ 3k + min(3c,7) + j − 1 − c.

For 1≤j≤9, 0≤c≤min(3,j−1) and k≤j, this implies k≥4 and j+k≥11. With k≤3 the right-hand side is at most 21, since min(3c,7)−c≤4. In fact that difference is at most 4 for all possible c, so the right-hand side is at most 3k+j+3. If k=4 this forces j≥9. If k=5 it forces j≥6. For k≥6, the inequality j≥k suffices.

## 2. A uses at most three walls by its tenth turn

B stays at e9 through A's tenth turn. Any A jump that increases the row must be a final diagonal from e8 via e9, since the straight continuation is off the board. A cannot occupy row 9 in a nonterminal state. Therefore A needs at least eight pawn moves that increase the row. Among ten total turns with k wall placements, A can use at most 2−k purely horizontal moves. A final diagonal could change the column without spending a separate turn, but all crossings of gaps 5, 6 and 7 occur earlier by ordinary steps.

- If k=0, A has at most two horizontal moves before crossing gap 5 and so can cross only in columns c–g. By B_3, the walls at gap 5 delete every crossing in columns b–g.
- If k=1, the wall at gap r deletes the d and e crossings. A has at most one horizontal move and can cross gap r only in column f. If the f crossing is open at r, the second strategy wall stops it at r+1. A had to spend its horizontal move to arrive in f and cannot switch away before crossing that gap.
- If k=2, A has no purely horizontal move. The e crossing at gap r is closed.
- If k=3, seven pawn moves cannot supply the eight required row increases.

All of the indicated walls arrive before the first possible crossing of the gaps they block. With B at e9, crossing gap 5 requires at least five A pawn moves.

## 3. A uses at least four walls by its tenth turn

If B stays at e9, A again requires eight pawn moves and has at most six. Otherwise let B_j be the first turn where the strategy has no available vertical wall as above, and let k be the number of A walls at B_j. We have k≥4 and j+k≥11. Before B_j, A has made at most j−k pawn moves, so its row is at most 1+j−k and A has had no contact with B.

Up through B_8, if j≤8, neither player can jump after the switch. This follows by induction as follows. After A_t and before B_t for j≤t≤8, the row of A is at most 1+t−k and the row of B is at least 9−(t−j). The row difference is at least 8−2t+j+k≥3, so B's move uses at most one downward edge. After B_t it is at least 7−2t+j+k≥2, so A cannot jump on the next turn. These bounds also allow a wall placement on either turn. Thus A has no jump through A_9. When j=9 this follows directly from B's standing at e9 before B_9.

By A_10 there are at most six A pawn moves and at most one is a jump. The maximum net row increase is then seven. This excludes a goal on or before A_10. Together the cases prove the theorem.

## 4. Checking the early geometry

The checker regenerates all 128 wall slots and all four board directions. It enumerates distinct states just before each of the first three critical B placements, filtering the A wall count by 1, 1 and 0 respectively. The cutoff at a given turn is exact for that bullet because A's wall count cannot decrease. In these states ordinary pawn moves suffice for A since B is at e9 and A has had at most three turns. A wall is generated only if geometrically compatible and both static routes remain. The checker verifies the specified B placement by the same two criteria, using breadth-first search from each pawn. It checks 131 states for B_1, 390 for B_2, and 10 for B_3. The count for B_1 includes all 128 wall openings and all three pawn openings. The waiting-wall intersection counts are also verified directly from wall and witness edge sets.

The Python checker and its output are alongside this proof. Execute the checker without Python optimization so that its assertions are enabled. The proof after B_3 uses the connectivity witnesses and row inequalities. It quantifies over the remaining legal histories without enumerating them.

The delay strategy can expend B's first nine walls while B stays at e9. A strategy that composes it into a root win would need a continuation covering every surviving state with the remaining inventories.

[Geometry checker](10-verify-opening-delay.py) · [Reproduction output](10-opening-delay-check.json)
