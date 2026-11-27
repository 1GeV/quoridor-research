# Two remaining western positions after d8

The parent is the position after half-turn 33 from the recorded standard-opening history. A is on d8, B is on h4 and to move, and their wall reserves are (5,7). After any of B's Hb8, Va7, or Va8, A can play c8. The legal replies then have the following certified coverage.

| B's first wall | Certified A wins after B's next reply | Unresolved B replies |
| --- | ---: | --- |
| Hb8 | 101 of 103 | Va7, Va8 |
| Va7 | 101 of 102 | Hb8 |
| Va8 | 102 of 103 | Hb8 |

If B begins with Va7 or Va8, A wins on the next move whenever B leaves c8–c9 open. If B begins with Hb8, an ordinary guarded route covers one reply and a legal wall followed by an ordinary guarded route covers 99. The last certified reply is Vb7. The resulting position after Hb8, c8, Vb7 equals the position after Vb7, c8, Hb8. The verified Vc7 continuation gives A a win within 93 half-turns from that position. The checker compares both pawn squares, the side to move, both reserves, and the full ordered wall layout.

The four remaining histories match in pairs. Hb8, c8, Va7 equals Va7, c8, Hb8. Hb8, c8, Va8 equals Va8, c8, Hb8. Both positions have A to move on c8, B on h4, and reserves (5,5). A strategy for either position settles both paths into it. Solving both establishes wins for A against all three initial walls and would raise coverage at the d8 parent from 101 of 106 to 104 of 106. Vc7 and Vc8 would still require their own continuations. The d8 parent and the standard opening remain unresolved.

The same one-guard test certified no replies after either of the two pawn starts from Vc7. The test only searches for short guarded routes and exact Vb7 transfers.

Reproduce the coverage and exact transpositions by running the [Python checker](frontier-roof-open-entries.py). See the [complete reply report](frontier-roof-open-entries-check.json) for the checked routes.


## Verified continuation of both positions

In both western residuals A places Vc7. After Va7, 90 B replies admit a protected ordinary pawn route. B's Vb7 transposes into the checked Vb7 family. The continuation wins within 25 half-turns from the residual.

After Va8, 94 of 95 replies to Vc7 admit earlier proofs. For the remaining Va6 reply, A places Vc5. All 84 B replies then admit a protected ordinary route, one after a further legal guard. The bound for this Va6 continuation is 21 half-turns. B may instead choose a slower defense against the original Vc7, so the bound for the full Va8 residual is 87.

The [composition checker](frontier-roof-western-compose.py) replays each recorded route or exact state transfer and verifies that every legal B reply is covered. It certifies 95, 27, and 89 half-turn bounds from immediately after Hb8, Va7, and Va8 respectively at the d8 parent. This raises the parent tally to 104 of 106, leaving Vc7 and Vc8 as immediate B replies. See the [composed replay](frontier-roof-western-composed-check.json), [Va7 policy](frontier-roof-western-Va7-adapt-check.json), [Va8 policy](frontier-roof-western-Va8-adapt-check.json), and [Va6 continuation](frontier-roof-western-Va8-Vc7-Va6-adapt-check.json).
