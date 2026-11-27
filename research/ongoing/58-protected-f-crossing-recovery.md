# Delaying B below the protected f crossing

Start at the exact third-roof position of Stage 56. On half-turn 19 A plays H(b,2), and on half-turn 20 B plays V(f,2), leaving A on g7 and B on d3. This reply geometrically protects f3–f2. H(e,2) overlaps H(d,2) and H(f,2) crosses V(f,2). A has eight walls left and B has six.

**Theorem.** A can win by half-turn 41 against B pawn moves and any further B placements satisfying the augmented-layout condition below. The strategy requires at most five additional A walls.

Assign weights to the replacement candidates.

| Weight | Wall |
|---:|---|
| 1 | H(f,1) |
| 2 | H(d,1) |
| 4 | H(b,1) |
| 8 | V(a,3) |
| 16 | H(h,1) |

Use the graph including the installed walls through half-turn 20 and the A candidates already placed. At each A turn begin the Stage 56 sprint if B's ordinary goal distance is at least six. Otherwise use the table.

| Sum of used weights | B cells | Next A wall |
|---:|---|---|
| 0 | d3 | H(f,1) |
| 1 | c3, d3, e3 | H(d,1) |
| 3 | c3, d3, f3 | H(b,1) |
| 3 | b3, c4 | V(a,3) |
| 7 | b3, c3, c4, d3, f4 | V(a,3) |
| 15 | f4, g4 | H(h,1) |

At every B wall turn during preparation, require that the placement preserves all edges within rows 7–9 and leaves the actual layout augmented by all unused candidates compatible and connected. An actual distance of at least six at the next A turn also suffices if the upper edges survive. After the sprint starts, preservation of the upper edges suffices.

The augmented layout at half-turn 20 is compatible and connected. Placing a listed candidate merely moves it from the unused list into the actual layout. The connectivity test for the augmented layout gives both static routes in the actual layout after this action. The table checker verifies the row gap before each B reply and includes all ordinary moves and waits. Deleting additional edges only increases the distance from a given B cell and can only remove ordinary moves. Thus Stage 57's argument applies. At most five preparation moves and six sprint moves give half-turn 41.

This handles one exact lower B wall that the previous candidate set cannot tolerate. Further placements that invalidate these replacement candidates require a separate continuation.

[Stage 57](57-third-roof-with-lower-waits.md) · [Checker](58-verify-protected-f-crossing.py) · [Output](58-protected-f-crossing-check.json)

