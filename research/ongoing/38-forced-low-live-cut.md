# A legal live cut is unavoidable under neutral wall pairing

Call a wall neutral if it preserves the vertical edges of file e. Start from the standard 9×9 empty opening with ten walls per side. Suppose B answers A's neutral wall placements with arbitrary legal neutral walls and answers A's pawn moves with arbitrary legal pawn moves. B may change this policy after a first cut.

**Theorem.** A can legally make the first cut of B's remaining center-file route at gap 1 or 2 by half-turn 9. The cut occurs with B strictly above that gap. In particular, a neutral wall-pairing policy cannot exclude both of the lowest two gaps from its continuation cases by exploiting geometric compatibility or the route rule.

## The wall moves

A opens H(b,1). React to B's first neutral reply as follows.

| B's first neutral wall | A's second neutral wall, if any | A's eventual cut |
|---|---|---|
| V(d,1) or V(d,3) | H(b,2) | H(d,2) |
| V(d,2) | None | H(d,1) |
| Any other neutral wall | V(d,2) | H(d,1) |

These are the choices of Stage 32. Every prescribed neutral wall is compatible, and the pawns are still at e1 and e9 when the neutral walls are played, so the e-file proves route legality. The table leaves the eventual cut compatible with the existing walls. Its only neutral guards are themselves incompatible, so any second B neutral wall also leaves it compatible.

## Pawn moves and route legality of the cut

Once the neutral pairs end, A steps to e2 and then e3. B has just two intervening pawn moves from e9. The pawns do not come into contact, and B is on row 7 or higher. A now places the specified cut. A's route is the uncut e-file suffix from e3 to e9.

At the time of the cut, B is in the same static component as e9. Its two pawn moves took place with the same walls and entirely above the affected gap, and neither move was a jump. To prove that B still has a route, consider these three walks from e9 to row 1.

- Descend e to row 7, move across that row to file a, then descend file a.
- Descend e to row 4, step across to file f, then descend file f.
- Move across row 9 to file i, then descend file i.

None of A's prescribed walls, including the cut, deletes an edge of any of these walks. Every B neutral horizontal wall cuts vertical edges in two adjacent files. It cannot cut e-file edges and can therefore damage at most one of the walks, since their descending files a, f, and i are pairwise nonadjacent. Every B vertical wall occupies two consecutive rows and therefore can damage at most one of the horizontal parts in rows 4, 7, and 9. B has used at most two walls, so at least one walk survives. This proves route legality.

A has used at most two neutral walls, two pawn moves, and one cutting wall before the exit. The cut lies below B and is the first center-file cut. For the Stage 34 descending B policy, B is at e7 at the exit. The theorem forces an early continuation case. It assigns no outcome to that case and leaves B free to choose a different earlier policy outside neutral pairing.

[Geometric obstruction](32-adjacent-guard-obstruction.md) · [Guarded race](34-endpoint-guard-race.md) · [Endpoint-guarded later loss](parallel-guarded-live-cut.md)
