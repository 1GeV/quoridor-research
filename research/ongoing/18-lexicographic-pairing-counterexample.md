# A failure of lexicographic wall pairing at the first central cut

Specify the following B policy before the first wall that cuts a vertical edge of file e. After each A wall while A remains in file e, B plays the first geometrically compatible vertical wall, ordered by its slot column and then its slot row. B answers all A pawn moves by the Stage 16 center-file race. Once A cuts file e, B may choose any legal moves.

Against this policy A can win by the 29th half-turn. The same witness applies to any variant of the pairing policy that makes the six listed replies on this prefix.

## The play

| Round | A | B |
|---|---|---|
| 1 | H(c,7) | V(a,1) |
| 2 | H(f,7) | V(a,3) |
| 3 | H(c,8) | V(a,5) |
| 4 | H(f,8) | V(a,7) |
| 5 | V(d,2) | V(b,1) |
| 6 | V(e,2) | V(b,3) |
| 7 | e2 | e8 |
| 8 | e3 | e7 |
| 9 | e4 | e6 |
| 10 | e5 | e4 |
| 11 | e6 | e3 |
| 12 | e7 | e2 |
| 13 | H(d,1) | arbitrary |
| 14 | e8 | arbitrary |
| 15 | e9 | game over |

B jumps over A in round 10. Until round 13 all walls preserve the file e routes. The four supporting horizontal walls overlap both wall attacks on each of e7–e8 and e8–e9. Thus all future walls preserve these two edges by geometry.

The first central wall, H(d,1), is geometrically compatible and leaves a route for B via e3–e4–f4–f3–f2–f1. It preserves A's path. A holds three walls after this placement and B holds four.

## All B continuations after the cut

From e2 after the cut, B's only pawn move is to e3. This follows from H(d,1) blocking the move to e1 and V(d,2), V(e,2) blocking both lateral moves. If B moves to e3 on its first reply, it cannot get to row 1 on its second reply. Each pawn move can reduce the row by at most one while A is far away at e7 and then e8. If B places a wall on the first reply, it remains on e2 and the move e2–e1 stays blocked. B cannot reach its goal on its second reply in that case either. B has no jump during these two turns. Thus A traverses e7–e8–e9 and wins at half-turn 29.

The checker reconstructs the six lexicographic wall pairs and the legal pawn race. It verifies all 82 legal B replies to the first central cut and 6,452 second-reply edges at the reached states. It confirms that A's e8 and e9 moves are legal in each branch. The certificate invalidates this specified matching policy against full A play. Stage 16's restricted-opponent theorem still applies on histories that keep the center file open. Other matching choices have separate continuation obligations.

[Independent rule checker](18-verify-cutting-counterexample.py) · [Verification output](18-cutting-counterexample-check.json)
