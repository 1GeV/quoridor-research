# Stage 168. Exact continuation after the two c5 double cuts

From the recorded standard-opening prefix, A is at d5 and B at f4 after half-turn 41, with B to move and reserves (4,5). After a first B wall, A c5, and a second B wall, the audited two-wall family reaches c5/f4 at half-turn 44 with A to move and reserves (4,3). Stage 168 proves a full-rule A win on 78 of the 94 layouts left by Stage 167. Those wins are within half-turn 67. Together the stages cover 3,874 of the 3,890 unordered layouts and 80 of the 95 immediate B actions at d5/f4.

Both double cuts are covered. Their two early walls remove c5–b5 and c5–c6.

| Walls at c5/f4 | A's move on half-turn 45 | All-reply deadline |
| --- | --- | ---: |
| H(c,5) and V(b,4) | V(d,3) | 67 |
| H(c,5) and V(b,5) | c4 | 65 |

For H(c,5) and V(b,4), the verifier checks all 82 replies to V(d,3). After H(a,7), H(a,8), H(b,7), H(b,8) or V(a,8), respectively, the next A action is H(a,8), H(a,7), V(b,8), H(b,7) or c4. The certificate branches on every legal B reply to these actions. The other 77 V(d,3) replies have a direct route certificate with an optional initial wall. After H(c,5) and V(b,5), the certificate checks all 88 replies to c4 and uses the corresponding route leaf.

The verifier replays each exact opening history from the empty board with ten walls per side. At each branching node it checks A's move and compares the policy's keys to B's entire legal reply set. At a route leaf, A makes ordinary moves on a specified path, optionally after placing one legal wall. Suppose B's first wall cutting the remaining path is W. Every legal pawn move up to that turn is included in the envelope on the leaf's starting graph. The envelope includes a stay and every open two-edge path through A, which covers diagonal moves enabled by wall deletion. When tested in isolation on the starting graph, W already removes A's last route or removes B's last route from every possible B square. Prior deletions cannot restore a route, so W would be illegal in the actual play. Thus A encounters no future cut, and the same envelope excludes occupancy of the planned destination and earlier B goal arrival. This induction proves the leaf deadline. A terminal A move ends the corresponding play.

The saved replay checks 5,000 exact replies and 5,019 route leaves. The two-wall histories are identified only when the layout, both pawns, turn and both stocks agree. The 16 remaining layouts and their 15 possible first-wall labels are recorded in the policy data. The bounded discovery cap gives no outcome information on those layouts. The standard opening remains open.

Run the verifier without arguments from the delivery directory, with Python assertions enabled.

    & 'python' -B '168-verify-d5-exact-residual.py'

[Verifier](168-verify-d5-exact-residual.py) · [Histories, policies and remaining layouts](168-d5-exact-residual-check.json)
