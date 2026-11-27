# The center-file strategy survives cuts behind B

Use the standard 9×9 empty opening with A first and ten walls each. File e is the center file. At any A turn with B on e in row b, call the vertical edges e1–e2 through e(b−1)–eb B's remaining center route. A horizontal wall cutting an e-file gap r is behind B at its placement if r≥b.

**Theorem.** There is a B strategy that wins by half-turn 36 against every A history that preserves B's remaining center route at all A wall placements along this strategy. A may cut e behind B, move either pawn direction, and place off-center horizontal or vertical walls. The condition is measured at the time of each wall action, with B's current position under this strategy.

In the unrestricted game the policy guarantees either B victory on time or a first A wall cutting B's current remaining center route. In particular the first closure anywhere in file e need not be an exit from the policy. A closure behind B can be answered by a pawn move.

## Strategy and legal moves

Before the first wall that cuts e, use Stage 16. Pair each A wall with a legal B vertical wall preserving e. On A's first e-cutting wall, switch to answering every A action with a pawn move. The paired wall turns before this switch do not change the pawns. Delete those paired rounds when numbering the remaining rounds; the first retained wall action closes e behind B by hypothesis.

B descends file e one row per retained round, unless it can jump forward. The suffix hypothesis gives all edges used by these moves. If A occupies e1 and B is at e2, B lands diagonally in row 1 when an open lateral edge at e1 exists. If both lateral edges at e1 are closed, the vertical walls closing them also close the corresponding edges at e2. The open edge e1–e2 and the legality of A's static route then imply that e2–e3 is open. B retreats to e3 and uses the following replies until victory.

If A remains at e1 by placing a wall, B switches between e2 and e3, pairing the wall before the policy switch if it has not yet occurred. A's static route keeps the required two vertical edges open. On A's first pawn move from e1, A must step to e2 when B is at e3, or jump to e3 when B is at e2. B immediately reaches e1 by a straight jump or ordinary step respectively. Finite stock forces A eventually to make a pawn move.

## A cannot win before the descent or retreat

Retained rounds numbered here start with A's turn. Up to the first retreat B reduces its row by at least one per completed retained round. Thus, at the start of retained round i, B's row is at most 10−i.

A's first pawn move increasing its row by two must occur in round 5 or later. A's row before its first such move is at most i in round i. Before B's first straight jump, B's row is exactly 10−i and an A forward jump requires A in row 9−i. Also B cannot make its first straight jump before round 4. Indeed in rounds i≤3, A cannot jump forward before B's first straight jump because i<9−i. After A's move in those rounds its row is at most 1+i≤4, whereas B's forward neighbor is at least row 6. These facts rule out an A forward jump in rounds 1 through 4. A diagonal jump increases its row by at most one.

A forward straight jump in round i lands in row at most 11−i. In particular A cannot reach row 9 during its first seven retained turns. If A has jumped forward, apply the bound to its last such jump, in a round i≥5, and add at most one row per remaining turn. If B has jumped forward before the time it would otherwise finish, B reaches row 1 by round 7 or enters the retreat maneuver by round 7.

It remains to rule out an A victory in round 8 when B has made no straight jump and has not retreated. In every retained round so far B made an ordinary step. If A has made no retained wall placement, same-colored starting pawns and paired ordinary steps give same colors on every A turn. A then has only ordinary pawn moves. To win on turn eight, A needs all eight forward e-file steps. On round 4 that path would cause B to jump straight from e6 over A on e5 to e4. This uses the then-open remaining center route and contradicts the case assumption.

If A did place a retained wall, A cannot gain eight rows in eight rounds using moves that gain at most one row. It must jump forward. The landing bound forces its last forward jump to occur in round 5, landing on e6. No earlier forward jump was possible. To reach e4 before the jump, A must use three forward moves in its first four retained turns. Contact with B is impossible on those A turns, since A starts each such turn in row at most i and B is in row 10−i. There must be a wall in those four turns, since four ordinary pawn actions preserve the same-color relation and would make the round-5 jump impossible. Thus there are exactly three pawn actions and all three are ordinary forward steps in file e. The wall was the first retained wall and closed a gap behind B. In rounds 1–4 that gap must be at least 6. After the jump A would need the ordinary steps e6–e7–e8–e9 in rounds 6–8. B is too far below for A to jump from any of these cells. The closed gap forbids this finish.

When B retreats, A is at e1 and the finishing argument above precludes any A win thereafter. This proves victory in every allowed history.

## Half-turn bound

There are at most ten actual A wall actions. With no retreat B wins by retained round 8, hence after at most eight actual A pawn turns. If B retreats by retained round 7, the finishing maneuver consumes exactly one more A pawn turn, so the same total applies. A retreat at round 8 requires at least one retained A wall in the first eight rounds. Otherwise same colors prohibit A from starting this pawn round adjacent to B on e2, so A could only reach e1 by a lateral step, leaving an open diagonal landing for B. Thus a round-8 retreat follows at most seven A pawn actions, and B finishes on or before the eighth. The total of at most eighteen B turns gives the bound of 36 half-turns.

The proof uses the existing geometric pairing lemma only until the first e cut. It applies regardless of how B chooses among the legal vertical replies in that prefix. The remaining continuation problem for this policy consists of A walls cutting B's current route from its cell to row 1. The witness in Stage 18 makes one such cut.

[Legal pairing and center-file strategy](16-first-central-wall.md) · [Example of an open live-route exit](18-lexicographic-pairing-counterexample.md)

## Independent audit

The Python audit enumerates a relaxed eight-round game. It retains exact e-file cut and endpoint lateral masks, and permits arbitrary availability of other grid edges on each move. Before the first e cut, omitted wall pairs may reduce the endpoint lateral mask. It confirms that A never wins on a retained turn, that B's specified descent replies are legal or enter the proved retreat maneuver, and that every retreat occurs with at most seven A pawn actions already used. It checks 199,999 transitions over all eight rounds. The audit does not search for wall-pairing replies.

[Audit](29-audit-rear-cuts.py) · [Output](29-rear-cuts-audit.json)
