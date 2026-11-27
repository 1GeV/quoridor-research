# Fourth defender wall after the c4/b4 jump

Start at c4/b4 after the legal opening prefix in the [three-wall proof summary](slice-c4-three-wall-proof-summary.json). The actual inventories are (3,4). Following the checked reduced-stock policy as A admits this continuation:

```text
A:b5 B:Ha1 A:b6 B:b5 A:b7 B:Va6 A:b6 B:Vc1 A:b7 B:a5 A:b8 B:Va8
```

At b8/a5 with A to move and actual stocks (3,0), B forces a win through any use of A's three walls. A's pawn has to leave b8 via b7. H(b,8) shuts the north edge, V(b,7) shuts the east edge, and V(a,8) shuts the west edge. A can still take the remaining route to row 9, so the placement is legal. The independent replay verifies the B win across 590,506 states, 61,250 layouts, and 1,746,645 transitions. The separate pawn-only fixture has a bound of 12 half-turns. [Full-stock replay](frontier-vb7-c4-fourth-wall-stock-proof-summary-verification.json) · [Zero-stock replay](frontier-vb7-c4-fourth-wall-zero-win-check.json).

The immediately preceding A turn at b7/a5 with (3,1) has a seven-half-turn A win beginning H(a,5). At the earlier A turn b7/b5 immediately after V(a,6), stocks (3,2), the same H(a,5) action yields another seven-half-turn A win. The independent replay of that earlier repair covers 31,865 transitions, of which 16,997 are wall actions. Two intermediate positions also have A-win certificates. The c4/b4 starting position with (3,4) remains open. [Immediate repair](frontier-vb7-c4-fourth-wall-predecessor-check.json) · [Earlier repairs](frontier-vb7-c4-fourth-wall-ancestors-check.json).

## Reuse of fixed-board ranks

At a reachable B-turn node that has exhausted the three-wall model, each compatible fourth wall is a bit. Compute legal jumps separately in each bit, including diagonals enabled by deleting a straight landing. Increasing old rank order gives a sufficient bound on each changed board. An A node accepts a bit if a legal move reaches a terminal A win or a retained lower-rank node. A B node accepts a bit when all legal replies meet that condition and at least one reply exists. Spend up to three more plies before joining a retained suffix. On unclassified legal exits, solve the complete fixed pawn game. Lean checks the abstract rank and repair bounds. The JavaScript implementation uses the same projected pawn moves as the last-wall batch solver. [Lean source](frontier-rank-transfer.lean) · [Probe](slice-c4-fourth-wall-probe.mjs).

The first 1,100 layout groups contain 14 losing post-placement exits in the no-reserve pawn game. They all arise from V(a,8). Some other descendant exits may be repairs when A's walls are included. The exact example above keeps all three A walls. [Sample and prefix](slice-c4-fourth-wall-probe-rank-transfer-1100.json).

## Earlier V(a,8) and the protected finish

Replacing B's H(a,1) with V(a,8) earlier in the same line makes H(a,5) illegal at b7/b5. At that modified position the exact (1,2) calculation gives B the win. With (2,2), A wins within 46 half-turns under the replayed strategy. The actual stock is (3,2), so A can leave the third wall unused. The independent (2,2) replay checks 462,604 states and 1,180,550 transitions. [One-wall calculation](slice-early-va8-any-single-wall-reference.json) · [Two-wall strategy replay](slice-early-va8-two-a-walls-certified.json.proof-summary-verification.json)

Adding a graph vertex joined to all of A's goal squares turns any indispensable next edge into a bridge toward that vertex. For a path of successive bridges, a defender wall cannot close the next edge because the rules require a route from A's current square. The prototype also checks the defender's distances to each departure square, arrival square and goal row. These bound the first possible contact, which must occur before any jump. The protected b7–b8–a8–a9 suffix survives all 31,864 checked transitions after H(a,5). The same detector returns the rotated route and rejects the version sealed by early V(a,8). [Geometry of the repair](parallel-ha5-transfer.md) · [Detector regression](frontier-goal-bridge.test.mjs)

## Reproduction

```powershell
node slice-c4-fourth-wall-probe.mjs 1100 rank-transfer
node slice-two-wall-exact.mjs --analyze frontier-vb7-c4-fourth-wall-cases-rank-transfer-1100.json frontier-vb7-c4-fourth-wall-stock-proof-summary.json 3,0 --stream=frontier-vb7-c4-fourth-wall-stock-proof.jsonl
& 'python' slice-verify-streamed-pawn.py --certificate frontier-vb7-c4-fourth-wall-stock-proof.jsonl --summary frontier-vb7-c4-fourth-wall-stock-proof-summary.json
```
