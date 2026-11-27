# Row reflection through the first horizontal-wall contact

Use the standard empty 9×9 opening, A first from e1, and ten walls each. B can play a legal policy up until the first A vertical wall or the first A entry onto row 5. If row 5 is entered first, the policy gives B a straight jump to row 4 in the same file. The wall layout at the next A turn contains only horizontal walls, is symmetric under row reflection, and the reserves are equal.

Consequently, a proof that B can prevent A from winning at every reachable exit of these two kinds would prove B safety from the standard root. For A restricted to horizontal walls and pawn moves, the only exits to check are the contact states. An infinite history in the prefix policy keeps A below row 5 and supplies B safety for that history.

## Wall and pawn replies

Let F(x,y)=(x,10−y). Reflect a horizontal slot H(x,y) to H(x,9−y). At the start of an A turn with A below row 5, require B to be at the reflected cell, the layout to be horizontal and reflection symmetric, and the reserves equal. This holds at the root.

If A places a horizontal wall, B places its reflection. Reflection gives compatibility with the previous symmetric layout. The two new walls lie in distinct gaps because 9−y differs from y for each integer slot row y. Their geometry is compatible. Each board row remains horizontally connected. Across a row gap the placed horizontal walls delete distinct pairs of edges, and up to nine edges were present. The number of deleted edges is even and at most eight. At least one edge connects each successive row pair. The wall graph is connected, which proves legality of B's reply for both pawns. Equal inventory gives B a wall to play.

If A plays a pawn move, the symmetric pawns have row difference at least two before the move. A therefore moves by an ordinary edge. When A remains below row 5, B reflects that ordinary move, and its destination above row 5 is unoccupied. When A first reaches row 5, it does so from row 4 in the same file. B is in that file on row 6. Both edges of the straight jump from row 6 to row 4 are open. The approach edge is the reflection of A's just-used edge, and the landing square is the cell A just vacated. This proves the asserted pivot state.

## A solved contact family with one reflected wall pair

Suppose at the pivot the two existing walls are H(c,r) and H(c,9−r) and both stocks are zero. This occurs under the above policy in the variant starting with one wall each, once the pair has been placed. A is at (x,5), B at (x,4), A to move. Then B forces a win within 2(3+k) half-turns, where k is the distance in files from x to the nearest file outside the pair of affected files {c,c+1}. The value k is 0, 1, or 2.

If necessary B moves laterally on row 4 toward this nearest clear file and then moves straight toward row 1 in a clear file. Every horizontal edge is open. If A occupies the next sideways cell, B can jump straight if the continuation is on the board. A sideways jump can reach or go beyond the nearest clear file in the same direction, and any file beyond it in that direction is also clear. If the straight continuation is off the board, the occupied cell is the outer clear file, so B can jump diagonally to row 3 in it. Once in a clear file, B can advance every turn, jump straight if necessary, and use a goal-row diagonal if A occupies its endpoint. B's row stays at most four and B uses at most k lateral turns and three advancing turns.

A has at most 3+k≤5 turns before the finish. If A goes below row 5 on any move, it takes at least one further move to return to row 5. A jump over B cannot land above row 5 because B never moves above row 4. A then needs four further turns to reach row 9. Hence such a play takes at least six A turns. If A stays in rows 5–9, A can only use ordinary moves. Contact with B while staying in that range could occur only from row 5 down to B in row 4, and any jump on that contact would leave the range. An ordinary route crossing the upper horizontal wall's gap needs four upward moves and at least k lateral moves to reach an open file. This also precludes A reaching its goal on time.

After a first A horizontal wall at one wall each, these arguments give a B safety policy over the entire branch. If the prefix reaches the pivot, B then forces victory. An early mirror prefix can cycle forever, which is why this proof by itself establishes safety for that whole branch. The stronger bound for unrestricted play at one wall each was independently verified in Stages 06–08.

For the standard stocks the pivot can retain many walls. To certify root safety by the reflection policy, each reachable first vertical wall needs a safety continuation and each horizontal contact exit needs coverage at its actual reserves.

[Standard rule assumptions and layer certificates](04-wall-layers.md) · [Earlier central-file policy](16-first-central-wall.md)
