# Exact horizontal wall reflection can fail after contact

Use the standard opening and the Stage 21 reflection up to the first contact. Write H(c,r) for a wall closing the vertical edges in files c and c+1 across rows r and r+1.

**Proposition.** A can reach a pivot under the Stage 21 policy with A on e5, B on e4, A to move, and one wall each. On this layout, after A steps to e6, for each legal B pawn reply A can choose a horizontal wall such that a reflected wall reply lets A force a win. After the reflected reply, the proof covers every legal B pawn sequence.

The nine horizontal walls placed by A in order are H(a,1), H(e,1), H(h,1), H(a,2), H(e,2), H(h,2), H(e,3), H(a,4), and H(h,4). Each is immediately reflected to gap 9−r by B. The alternating pawn rounds are (d1,d9), (d2,d8), (d3,d7), (d4,d6), (e4,e6), and (e5,e4). The last move is B's straight jump.

| B's pawn reply to e6 | A's wall | B's exact reflection | A's subsequent route |
|---|---|---|---|
| d4 | H(c,3) | H(c,6) | f6, g6, g7, g8, g9 |
| f4 | H(g,3) | H(g,6) | d6, d7, d8, d9 |
| e5 | H(c,3) | H(c,6) | f6, g6, g7, g8, g9 |

The checker replays the opening and confirms that the three rows enumerate every legal B pawn reply. It checks both wall actions in each row, including preservation of both static routes. Once the walls are exhausted, it propagates all possible B positions along A's listed route. The corresponding numbers of B reply edges are 64, 33, and 74. Every prescribed A move remains legal, and no checked B reply reaches row 1 before A reaches row 9.

The proposition addresses a specific continuation of the symmetry policy. The alternatives to cover for the unrestricted pivot include B spending its wall immediately in response to e6 or using a different wall after A spends its last one. The check uses straight-jump priority, diagonals also at the board edge, and immediate goal termination.

[Verifier](23-verify-post-pivot-reflection.py) · [Output](23-post-pivot-reflection-check.json)
