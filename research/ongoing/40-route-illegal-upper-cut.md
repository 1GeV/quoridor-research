# A route-legality trap after the adaptive upper guard

Use the standard empty 9×9 opening. Suppose B makes the Stage 31 endpoint replies, followed by V(f,7) and the Stage 39 response to A's fourth wall. Suppose that on later neutral wall rounds B makes the first compatible vertical reply ordered by file then gap, and that B descends file e on pawn rounds.

**Theorem.** A can force a win by half-turn 35 against this prefix policy, with either finishing endpoint guard. After A's first cut of B's remaining e-file route, B may play any legal action. The proof relies on the route rule. The slot H(e,7) is geometrically compatible but becomes illegal when it would interrupt A's sprint.

## The prefix

Play these nine neutral wall pairs while both pawns remain on file e.

| Pair | A | B |
|---|---|---|
| 1 | H(c,6) | V(d,1) |
| 2 | H(f,6) | V(e,1) or H(f,1) |
| 3 | H(c,7) | V(f,7) |
| 4 | V(d,3) | V(e,8) |
| 5 | V(d,5) | V(a,1) |
| 6 | V(d,7) | V(a,3) |
| 7 | V(e,3) | V(a,5) |
| 8 | V(e,5) | V(a,7) |
| 9 | H(c,8) | V(b,1) |

The response V(e,8) in pair 4 is the default in Stage 39. The five following B placements are the lexicographic vertical replies. All wall pairs leave the e-file open. A moves to e2, e3, e4, e5, and e6. B replies e8, e7, e6, e4, and e3. The move to e4 jumps over A on e5. A uses its last wall on half-turn 29 to place H(d,2). It cuts the live edge e2–e3 and is legal. A retains its e-file route upwards. B can follow file e upwards to e9, leave through d9, then go via d8 and c8 to file b and down. B has one wall left and is to move.

## Route protection and the finish

A next follows e7, e8, e9. Both cutting slots at gap 6 and both at gap 8 are geometrically incompatible. So is H(d,7). The remaining attack H(e,7) would turn the set {e3,e4,e5,e6,e7,f7} into a connected component. Its lower end is closed by H(d,2). Its west side is closed by V(d,3), V(d,5), and V(d,7). Its east exits from e3 through e6 are closed by V(e,3) and V(e,5). The eastern branch at f7 is closed by H(f,6), V(f,7), and the proposed wall. The component contains neither goal row. Thus H(e,7) is illegal while A is at e6 or e7, even if B makes other placements first. Once A arrives at e8, the attacked edge is behind it.

For each of B's first three turns after the cut, the row gap is at least three immediately before B moves. Initially A is on row 6 and B on row 3. Each B reply can change its row by at most one because the row gap forbids contact. A then advances by one along the protected route and restores the gap. B's only initial pawn move is to e4 because the two lateral edges at e3 and the edge to e2 are closed. B cannot then descend three rows in its two remaining turns. If B places a wall initially, it stays on e3 with the edge to e2 closed. A two-turn finish would require two immediate downward steps. This proves the forced A finish.

The verifier replays all moves and checks the lexicographic choices. It confirms all route-cut slots, regenerates the six-cell component, and checks both finishes against a relaxation containing every possible B reply. The relaxation lets B wait in place to represent any wall action. Since no contact can occur and no legal wall can break the remaining route, this covers all real wall and pawn choices.

The scope is the stated prefix policy, including the later lexicographic replies. Other B decisions before the cut may prevent the trap. The Stage 39 geometric claim holds throughout this witness. It therefore cannot by itself supply a continuation for Stage 34.

[Independent verifier](40-verify-route-illegal-upper-cut.py) · [Verification output](40-route-illegal-upper-cut-check.json) · [Adaptive geometric reply](39-upper-run-denial.md)
