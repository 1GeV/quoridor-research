# A second B wall is also required at the sparse gap-2 exit

The standard opening reaches two sparse first-live-cut positions under the Stage 43 race. Let k be 1 or 2. The positions have A on e(8−k), B on e(k+1), and H(d,k) as the only wall. B is to move and stocks are (9,10). For k=2, A plays e2,e3,e4,e5,e6 and then H(d,2). B replies e8,e7,e6,e4,e3. The cut is at half-turn 11. For k=1, add the round e7,e2 and instead cut with H(d,1) on half-turn 13.

**Theorem.** In each position, A can ensure victory by half-turn 23 unless B uses at least two more walls before the victory. A uses at most two further walls. Reflecting the files gives the same result for H(e,k). Stage 46 proves the k=1 case separately. The extra jump check below covers k=2.

## Routes and race times

Write B1,A1,B2,A2,… for actions after the cut. Put n=k+1, the length of A's straight sprint. A initially considers that sprint. When the sole permitted B wall hits a remaining sprint edge, A takes a single lateral step on its current row to the side whose neighboring file is not covered, then advances straight in that file. The cutting wall is horizontal and closes only one gap of file e. The bypass adds one move to the remaining sprint. If B places a second wall the alternative in the theorem has already occurred.

B must cross gap k and descend a total of k rows from row k+1 to win. The original cut closes the crossings on d and e. An extension H(f,k) closes f and g too. Following this extension, B on f(k+1) needs at least k+2 pawn moves to win. It must move at least twice laterally before crossing. These lower bounds count ordinary moves, as justified below.

## B starts with a pawn move

The only B1 pawn destinations are d(k+1), f(k+1), and e(k+2). If B1 is d(k+1), B still needs at least k+1 ordinary moves because crossing gap k requires a lateral step. If B1 is e(k+2), the same bound follows from the k+1 descents needed from that row. A can win by its nth action with only n−1 B turns after B1. If B uses a wall to extend A's route by one move, that costs one B turn, so there are still at most n−1 B pawn actions after B1. A other than the bypass just advances.

If B1 is f(k+1), A1 is H(f,k). B retains its route via h(k+1) and down file h. A then takes its n-step sprint. B has only n turns after the extension before A would finish. A B wall that lengthens A's route adds one turn to A's finish but leaves the same bound n on subsequent B pawn actions. B needs at least k+2=n+1. A finishes by its (n+2)nd action.

## B starts with a wall

If B1 leaves the sprint open, A needs n moves. B has n−1 pawn turns before A finishes but needs at least k+1 from e(k+1), since its own straight crossing is cut.

If B1 hits the sprint, A1 places H(f,k). A's bypass takes n+1 moves. The upper B wall is at gap 8−k or above, so it does not interfere with the lower routes. B2 must move to e(k+2), d(k+1), or f(k+1). From e(k+2) the closest open crossing of gap k is at least two files away, so B needs at least k+3 ordinary moves. A begins the bypass at A2. B has only n+1=k+2 moves before A finishes.

If B2 is d(k+1), A2 places H(b,k), leaving crossings at a, h and i. From d the closest is a, three files away. If B2 is f(k+1), A2 places H(h,k), leaving crossings at a, b and c. From f the closest is c, three files away. These extensions are legal. B has a path along row k+1, then down one of the remaining files. A's upper bypass is untouched. B in either case needs at least k+3 moves, with only k+2 before A reaches row 9. A finishes on its (n+3)rd action. Counting from the respective cut, this is half-turn 23 for both seeds.

## Jump exclusion

The initial row gap A minus B is at least three. Before a B turn with a gap at least two, B cannot jump and can increase its row by at most one. Whenever A advances one row, that pair of turns does not reduce the gap. A's bypass is a legal ordinary move because the attacked edge is vertical and the destination on the same row is unoccupied. It remains to bound the gap on the pairs in which A does not advance.

- When B1 goes west or up, A advances. The only subsequent nonadvancing A action is the first lateral bypass, whenever an attack occurs. It immediately follows the B wall and keeps the gap unchanged.
- When B1 goes east, A1 places the extension. Both pawns keep their rows on that pair. If needed, the lateral bypass again immediately follows a B wall.
- When B1 is an upper attack, A1 places the first extension and both pawns keep their rows. If B2 goes up, A2 makes the lateral bypass and the gap falls by at most one. If B2 goes laterally, A2 places the second extension and the gap is unchanged. A3 then makes the bypass and the gap falls by at most one. Subsequent A turns advance.

Thus the gap is at least two at the start of each B turn, including when k=2. After any ordinary B move, A's lateral destination is clear and any forward destination is farther away from B. This induction justifies both the movement and the lower bounds without any pawn-contact assumption.

The bound is on the number of defensive walls forced along an A strategy. The standard stocks at the seeds still permit nine or ten B wall actions, so the exact full-stock outcomes require further argument.

[Stage 45](45-late-cut-tempo-and-upper-reply.md) · [Stage 46](46-sparse-gap1-second-wall.md)

