# Solving a fixed wall-layout slice

The Lean certificates compose a fixed-layout calculation with already verified continuations. A winning certificate can exit the slice into an existing full-game win. The other moves decrease a local rank. A safety certificate can stay in the slice forever or pass into a verified safety continuation. The finite arena supplies a common deadline when all defender replies lead to wins with different bounds.

The JavaScript study solves 10,242 legal pawn and turn states in each of five layouts, with a single wall remaining for either side. An unresolved wall placement is treated as an immediate A win in one calculation and an immediate B win in the other. Agreement fixes the outcome for that reduced-stock game. The experiment checks that settling more exits cannot invalidate an existing classification and that every state is classified after all exits have been solved.

| Reference position | Stocks A/B | Root outcome | Child layouts evaluated at first agreement |
| --- | --- | --- | --- |
| c6/f4, B to move | 1/0 | A | 0 of 93 |
| c6/f4, B to move | 0/1 | A | 93 of 93 |
| c4/d4 pawn contact, B to move | 1/0 | A | 0 of 87 |
| c4/d4 pawn contact, B to move | 0/1 | A | 87 of 87 |
| c6/f4 after V(b,5), V(c,4), H(c,5), A to move | 1/0 | A | 32 of 84 |
| c6/f4 after V(b,5), V(c,4), H(c,5), A to move | 0/1 | B | 0 of 84 |
| Empty board | 1/0 | A | 1 of 128 |
| Empty board | 0/1 | B | 0 of 128 |

Counts are from checkpoints in the ordering by the number of states admitting each wall. The two c4 and c6 A wins with one B wall still needed all their child layouts. For the difficult c6 double cut, the outcome differs between the two reduced inventories. The actual inventories there are (3,3).

[Lean composition](SliceCertificates.lean) · [Experiment source](slice-one-wall-bounds.mjs) · [Full results](slice-one-wall-bounds.json)

## Three defender walls after the jump to b4

After the exact c4/d4 contact and B's jump to b4, an independently replayed policy wins from c4 with A to move, A holding zero walls and B holding three. The solver iterates layouts, uses previously solved outcomes for exits that spend a wall, and extracts a rank within each fixed layout. The Python verifier replays every defender move. It checks 2,412,428 reachable states and 7,402,527 transitions across 97,645 layouts. Move ranks decrease within a layout. Any exit to a different layout decreases B's stock. The same position with B holding two walls has a verified 23-half-turn deadline.

The original position holds (3,4). Its outstanding obligation is a strategy with the fourth B wall in play.

[Layer solver](slice-two-wall-exact.mjs) · [Streaming checker](slice-verify-streamed-pawn.py) · [Three-wall check](slice-c4-three-wall-proof-summary-verification.json) · [Two-wall check](slice-c4-two-wall-certificate-verification.json)
