# A rear wall replaces the neutral wait

Use the standard 9×9 empty opening, with A at e1 to move, B at e9, and ten walls each. A aims for row 9 and B for row 1. A live cut is an A wall that deletes a vertical edge from B's current center-file route down to e1.

**Theorem.** B has a policy that either wins by half-turn 36 or encounters a first live cut. Up to that exit, B spends at most one wall. If B uses a timing correction on turn four, the correction itself cuts file e behind B. B then immediately resumes the descent on every A turn, including wall turns.

## Policy and legality

Use the Stage 41 descent and endpoint finish. On B's fourth turn only, if A is at e4, B is at e6, A has spent exactly one wall, and file e is intact, place H(d,7) if compatible with the existing wall. Otherwise place H(d,8). Never insert the neutral waits of Stage 41. The route condition for A live cuts still refers to the portion strictly ahead of B.

At the correction there is exactly one installed wall, and it preserves all file-e edges. It can conflict with at most one of H(d,7) and H(d,8). A same-orientation conflict needs the same gap, and a crossing needs the same slot anchor. B still has the uncut route e6 to e1. Write r for the chosen gap. From e4, A can proceed to er and bypass the cut on the west using c, or on the east using f. The two bypasses travel laterally on row r to the named file, ascend one step there, and return to e on row r+1. Their edges survive H(d,r). The installed wall cannot damage both bypasses. A vertical wall can only hit the lateral edges on one side of e, and a horizontal wall cannot hit both the crossings on c and f. The remainder of A's route uses the open file e. Therefore the correction is always legal.

## Timing proof

Before a correction, including on histories where it never occurs, B makes the same decisions as in Stage 41. Its proof handles descent to the first endpoint maneuver or victory by B turn eight, with at most eight A pawn moves in total. Any live cut terminates this claim at the corresponding exit.

After the correction, count new rounds from the very next A turn. As long as there is no live cut, B can take a descending ordinary step or a forward straight jump, except during the endpoint maneuver. In this first new round only e5 can take A above row four, because A starts at e4 two cells from B. If A takes e5, B jumps to e4 and reaches row 1 or enters the endpoint maneuver by its fourth new turn. A cannot arrive on row 9 in four new turns. Without another forward jump it gains at most one row per turn from e5. A later forward jump lands at row at most five because B's row is at most four after its jump. Using the last forward jump gives the same exclusion.

Otherwise A ends round one at row at most four, and before any endpoint maneuver B's row at the start of new round i is at most 7−i. A finish by round five requires a forward jump. If the last such jump is in round i≥3 it lands at row at most 8−i, leaving insufficient remaining turns to reach row 9. Thus the only possible route to row 9 by round five jumps on round two from e4 over e5 to e6. It then requires all three ordinary forward steps along e. The correction has already deleted one of those steps. The first-round B jump case and the no-first-round B jump case both exclude an A finish before B wins or starts its endpoint maneuver.

The endpoint maneuver is unchanged. If B on e2 faces A on e1 and both lateral edges from e1 are closed, the corresponding edges from e2 are also closed. Legality for A forces both e1–e2 and e2–e3 open. B alternates e3 and e2 on A wall turns. A's first pawn move takes it to e2 or e3, allowing B to reach e1 that turn. The maneuver consumes precisely one further A pawn move. If B first retreats on the fifth new turn, some A wall has occurred in those five turns. Otherwise A and B start with the same checkerboard color and retain it at the start of every A turn before any B jump. If there is no wall in these rounds, same colors prohibit a jump on A's fifth turn. B occupies e2, so the only ordinary arrival at e1 is lateral. That arrival gives B a diagonal finish. A B jump would have brought the retreat forward to turn four or earlier. Thus the same count as Stage 41 gives at most five A pawn moves after the correction, including any endpoint maneuver, and at most eight overall. A has at most ten wall turns, so B finishes by half-turn 36.

## Consequences for the continuation

A neutral correction followed immediately by permanent pawn-only descent can fail even while A preserves every live edge. A places another neutral wall, B steps to e5, A jumps to e6, and the ordinary e-file sprint wins before B's last step. Another compatible neutral wall always exists with two walls placed. The two fixed rear slots above avoid both this timing loss and the Stage 42 wait transposition.

The Stage 42 witness first uses H(c,7). The new reply is H(d,8), and the next prescribed wall H(f,7) now receives e5. The half-turn 25 cut state cannot recur by the Stage 42 schedule. Maxwell's guarded witness starts with H(c,6). The new reply on turn four would be H(d,7), provided A follows the correction prefix using that wall and three forward steps. Stage 43 reaches neither of Maxwell's specified wall-pair schedules. A may still produce an earlier legal live cut. Stage 44 bounds those exits and provides examples.

[Stage 41](41-advance-on-wall-turns.md) · [Stage 42](42-timing-correction-transposition.md) · [Maxwell's guarded loss](parallel-guarded-live-cut.md)

