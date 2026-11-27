# The 25 rank-six upper replies against arbitrary lower walls

Take the Stage 61 entries on half-turn 20 at which g7 has uniform upper-strip rank six. The pawns are on g7 and d3. A has eight walls remaining.

**Theorem.** From each of these 25 entries, A wins by half-turn 39 whenever every subsequent B wall preserves the induced graph on rows 7–9. A uses at most four further walls.

A first places H(f,2). The checker verifies both routes and enumerates the exact B replies. Those replies start separate certificates for the actual resulting layout.

A starts the rank-six sprint when B's ordinary distance to row 1 is at least six. Otherwise the preparation certificate prescribes a legal wall and verifies that the new B distance, measured from the unchanged B square, is at least six. A then starts its sprint if B places any strip-preserving wall. Such a wall leaves the pawn square unchanged and can only increase the ordinary distance. The rank-six policy survives these deletions by Stage 61. At a preparation node, all earlier B replies within its certificate were pawn moves, so the layout used for legality checks equals the actual layout. The checker verifies a gap of at least two rows before the B reply and recurses on every open neighbor. This checks all remaining B pawn continuations. In each branch the preparation consumes at most four A turns, including H(f,2).

The separate replay mode reads the saved strategies, regenerates the 25 entry ranks, verifies the exact 1,934 first lower-wall replies and 75 first pawn replies, and checks the continuations. It confirms 3,468 sprint entries triggered by a wall and 8,820 at leaves of the pawn continuation tables, with multiplicity. It checks the ordinary distance directly at each entry. The four preparation turns and six sprint turns give the bound of half-turn 39.

The deadline in Stage 61 is two half-turns earlier when B preserves that stage's augmentation. Stage 65 covers arbitrary strip-preserving replies. Together with Stage 64, the result covers 26 first upper replies under a single geometric condition on later B walls. The five other first upper replies and later upper attacks require further work.

[Stage 61](61-upper-rank-preparation.md) · [Stage 64](64-all-lower-walls.md) · [Checker](65-verify-rank-six-preparation.py) · [Certificate](65-rank-six-preparation-certificate.json) · [Replay totals](65-rank-six-preparation-check.json)
