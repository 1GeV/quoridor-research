# Advance on early wall turns with one timing correction

Start at the standard 9×9 empty opening. A moves first and both players have ten walls. Call an A wall a live cut if it deletes any edge of the vertical file-e route from B's current cell to e1. The condition is checked immediately before the wall action.

**Theorem.** B has a policy that wins by half-turn 36 on every history in which A makes no live cut. B answers A's first three turns with pawn moves, including if A uses any or all of those turns to place neutral walls. B places walls only for the timing correction and the paired waits that immediately follow it. In the full game the strategy has a continuation obligation at the first live cut.

This gives a different prefix for the live-cut problem. In particular the eight or nine neutral wall pairs before the first pawn move in the known endpoint-guarded losses cannot occur against this strategy.

## Policy

The default reply is to descend file e, jumping straight down if A occupies the next cell. Use the endpoint finish from Stage 29 when A occupies e1. B jumps diagonally if a lateral edge from e1 is open. With both lateral edges closed B retreats to e3, alternates e2 and e3 on A walls, and finishes after A's first pawn move. The legality of A's static route forces e1–e2 and e2–e3 open during that maneuver. Both lateral edges at e2 are closed by the walls that close e1's lateral edges. Thus from e1 A must step to e2 if B is on e3, or jump to e3 if B is on e2. B immediately reaches e1 after either move.

There is one special decision on B's fourth turn. If the pawns are at e4 and e6 after A's action, A has placed exactly one wall, and the whole e-file is still open, B places a compatible vertical wall instead of stepping to e5. Call this the correction. B then answers each A wall that keeps the whole e-file open with a compatible vertical wall, keeping the pawns on e4 and e6. This lasts until A moves its pawn or until it cuts file e. If the cut is behind B, answer it with a pawn move. If the cut is live, it is an exit. Beginning with the first pawn reply after the correction, resume the default reply permanently.

B can make the correction and the subsequent paired replies. At the correction B has used no walls and A has used one. After any subsequent A wall while B waits, A has used one more wall than B, so B has a wall available and the board has at most nineteen walls. The pawns stay on the fully open e-file. Among the eight column boundaries, some boundary has at most two walls anchored on it. Each of those walls excludes at most three of the eight vertical slots on its boundary. Some compatible vertical slot is therefore available. It preserves both e-file routes.

## Before a correction

Number rounds starting at one. A's wall action consumes a round even though its pawn stays put. Until the first retreat, B's row at the start of round i is at most 10−i, unless B uses the correction. The first B straight forward jump cannot occur before round 4, and the first A straight forward jump cannot occur before round 5. For i≤3, before a first B jump, A starts in row at most i and B in row 10−i. A cannot jump forward and its destination is at most row 1+i, below B's forward neighbor. In round 4 A also starts at least two rows below B. This proves both first-jump assertions.

An A forward jump on round i lands at row at most 11−i. All other A actions gain at most one row. If A makes a forward jump before a putative finish, use the last such jump and add at most one row per remaining turn. A cannot reach row 9 before round 8. A cannot win after the retreat starts, by the endpoint maneuver. A B straight forward jump reduces the descent to at most seven B turns before victory or retreat.

Suppose there is no correction and B has taken only ordinary descending steps before A's eighth action. If A has used no wall, both pawns have the same checkerboard color on every A turn up to a first jump. An A finish on turn eight would require eight ordinary steps in file e, making B jump on round 4. Otherwise an A finish on turn eight requires a forward jump, whose last occurrence must be on round 5 and land on e6. Before that jump A must be at e4. The first four turns then consist of three ordinary forward steps in e and exactly one wall. Four ordinary pawn turns would preserve the same-color relation and prevent the jump on turn five. For the rest of the finish A would need three ordinary forward steps along e.

If there was a center cut in the first four rounds, it closed a gap at or above B's then-row, which was at least six. It therefore destroys one of those three steps. If there was no such cut, the correction was required on round 4. This excludes a finish in round eight before B. A can place further rear walls, but deleting edges cannot restore the necessary center-file steps.

## After a correction

Count new rounds starting with the first A action that B answers by advancing after the correction. Paired waiting turns are omitted from this count. The pawns start on e4 and e6. On the first new round A can move to e5 and cause a straight B jump to e4, move to a cell of row at most four distinct from e4, or spend a wall cutting e behind B. A lateral or backward pawn action cannot use a jump because the pawns start two rows apart. A legal rear wall at this point can only cut a gap at least six.

If B jumps in the first new round, A cannot reach row 9 before the fifth new round. A is on e5 after round one, and every later A jump lands in row at most five while B descends. B reaches its goal or starts its retreat by the fourth new round. If B later jumps during the same descent, the time to victory or retreat is still at most four new rounds.

If B does not jump in the first new round, A ends that round at row at most four. With no B retreat, B's row at the start of new round i is at most 7−i. Thus an A forward jump in new round i≥3 lands in row at most 8−i, at most five. Even with one advance per remaining turn, such a jump cannot yield an A finish by the fifth new round. A without a forward jump cannot do so either. The only remaining possibility is a forward jump over B on the second new round, starting at e4 and landing on e6. This requires that the first new A action was a wall, since its pawn started on e4 and still occupies e4. That wall was a rear cut at gap 6, 7, or 8. The three remaining ordinary e-file steps are unavailable. B therefore wins or starts the retreat before A can finish.

## Time bound

Without the correction, B finishes its descent or retreats by its eighth turn. A retreat on turn eight requires that A has already spent a wall, because otherwise A's same-colored start at B=e2 precludes a jump and any arrival at e1 must use a lateral edge. B can use that edge for the immediate diagonal finish. A retreat by turn seven can consume at most one more A pawn move. Hence A makes at most eight pawn moves in the whole play.

With the correction, A makes three pawn moves in the first four rounds and none in the paired waiting turns. In the new rounds B descends or retreats by round five. A retreat in round five requires at least one wall in those rounds by the same-color argument beginning at e4 and e6. A retreat by round four consumes at most one more A pawn move. Thus at most five further A pawn moves occur, for a total of eight. A uses at most ten A wall actions, giving at most eighteen B turns, or half-turn 36.

If a first live cut occurs, the theorem classifies it as an exit. It gives no result about its continuation. Early neutral wall pairs and the choice of geometric guard after each such wall are no longer required for this prefix.

[Earlier rear-cut race](29-rear-central-cuts.md) · [Endpoint-guarded loss](parallel-guarded-live-cut.md) · [Later route-legality trap](40-route-illegal-upper-cut.md)
