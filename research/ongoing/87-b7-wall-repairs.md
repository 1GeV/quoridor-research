# Stage 87 — Exact five-half-turn results for the b7 exceptions

After either Stage 86 history, B can reply to b7 with V(b,7) or V(b,8). A then wins in exactly five half-turns by playing V(a,7), b8, b9 on its three turns. The policy covers every legal B reply, including wall placements, from reserves (4,4). In the V(c,8) history after V(b,8), H(c,7) also works as A's initial wall. These are the only first A actions that force wins within five half-turns at the four positions. The other five Stage 86 exception walls give B a defense through five half-turns in both histories.

| B's initial c-file wall | B reply to b7 | A's winning first wall | First B replies checked | Second B replies checked |
|---|---|---|---:|---:|
| V(c,7) | V(b,7) | V(a,7) | 83 | 6,599 |
| V(c,8) | V(b,7) | V(a,7) | 85 | 6,929 |
| V(c,7) | V(b,8) | V(a,7) | 84 | 6,761 |
| V(c,8) | V(b,8) | V(a,7) | 86 | 7,097 |
| V(c,8) | V(b,8) | H(c,7) | 86 | 7,186 |

## Why the repair works

From A at b7 and B at b4, each listed A wall is legal. The only wall slots that can delete either edge of b7–b8–b9 are H(a,7), H(b,7), H(a,8), and H(b,8). In each of the five repairs, those slots either conflict with the layout or disconnect one of the players from that player's goal. For V(a,7), all compatible cutters lose B's route at B=b4. For H(c,7), the compatible cutters lose A's route at A=b7. The verifier checks every legal B move and both edges at the respective step, including the possible movement of B before the second cut. B starts at b4 and remains too far away to occupy either target or reach row 1 by the deadline. This use of the route rule explains why the repairs are missed if all geometrically compatible placements are treated as legal threats.

## Defense certificates for all other first actions

The machine-readable certificate assigns a legal first B reply to every other legal A opening action at these 14 positions. It also assigns a legal second B wall for every A pawn move that would otherwise threaten a finish on A's third turn. The independent replay checks legality and the no-finish conclusions. At the first B reply the pawns start with B at b4 and A on row 6, 7, or 8. Any first B pawn reply is ordinary and ends on row 3–5. After B's second reply, B is still below row 8, since even a jump from row 5 reaches at most row 7. An A move to row 9 must therefore be an ordinary step at both remaining A turns. If A has no immediate finish after B's first reply and spends the next turn on a wall, edge deletion cannot create an ordinary finish. If that A turn is a pawn move and leaves no immediate finish on the current layout, B can choose any legal pawn action. Otherwise the certificate supplies the legal second cutoff. A legal pawn reply exists whenever B has a static route to row 1. Along a simple route, an unoccupied first square is an ordinary step. If A occupies the first square, the straight jump is available, or the second route square yields a diagonal. A's initial position at b7 has no immediate goal move.

The complete replay verifies 1,258 first A actions across the 14 boards. Five are successful repairs. B defeats the five-half-turn deadline after each of the other 1,253 actions. The winning repairs consume A's first turn and so cannot win within three half-turns. No other opening action wins within five, which makes the four certified win ranks exact.

Combining Stages 86 and 87 proves a win in at most five half-turns after 87/92 and 89/94 immediate B replies, respectively. The five remaining replies in each case are H(a,7), H(a,8), H(b,7), H(b,8), and V(a,8). For each one, the five-half-turn defense is complete and the longer game remains open. The earlier legal B replies on the histories to b7 also remain outstanding.

[Exact histories and defense witnesses](87-b7-five-ply-defense.json) · [Standalone replay](87-verify-b7-exact-five-ply.py) · [Replay results](87-b7-exact-five-ply-replay.json).
