# Exact classification of fast uncorrected center-file exits

Use the Stage 43 prefix from the empty standard board. Suppose the first A live cut occurs before B has used a correction. Assume that at the cut both pawns are on e, A is at row a≥6, B is at row b, and a+b≥9. Assume only that A's remaining e-file sprint to row 9 is open immediately before the cut. Rear edges below A need not be assumed open.

**Theorem.** The prefix consists of the straight pawn race and has no earlier wall. When A plays the cut, the configurations are e6/e3 on half-turn 11 or e7/e2 on half-turn 13. At e6/e3 the cut is at gap 1 or 2. At e7/e2 it is at gap 1. Each cut is H(d,r) or H(e,r) at the indicated gap r. Each of the six placements is legal and leaves stocks (9,10).

## Timing inequalities

Let the cut be A's action in round t. The endpoint maneuver cannot already have started because A is on row at least six. Every B reply has therefore descended one row by an ordinary step or two by a straight jump. With J such jumps, b=10−t−J and a+b≥9 gives a≥t+J−1.

If A has made a forward straight jump, take its last such jump in round j. The earliest possible round is five by the initial Stage 41 timing. Let J' count B jumps before round j. The landing row is 11−j−J'. Subsequent turns gain at most one row each, so a≤10+t−2j−J'. For j≥6 this contradicts a≥t+J−1. For j=5 and J'≥1 it also contradicts that bound, since then J≥1.

The remaining jump would start from e4 and arrive at e6 in round five, with J'=0. The preceding four A actions had no contact and consist of three ordinary north steps and a wall. Four ordinary pawn moves could not finish on the opposite checkerboard color at e4. B was at e6 before replying on round four. Since the correction did not trigger, the A wall cut file e. It cut a rear gap r≥6 to avoid an earlier live cut. Since A's remaining sprint is open now, r<a.

After the jump A has t−6 further actions before the live cut, in which it must climb from row 6 to row a. The slack relative to advancing on every action is t−a≤1. Thus no action decreases A's row. B has moved down to e4 after the jump and continues descending, so the row gap is at least two on every subsequent action. No jump can assist A in changing files. An excursion from e that returns to e uses at least two lateral actions and exceeds the slack. A must therefore stay on e and cross the already closed gap r, which is impossible. A has made no forward straight jump.

## Wall count and exact history

Without a forward jump, A requires at least a−1 pawn moves and has at most t−a≤1−J earlier wall actions. If there is one earlier wall, J=0 and all of A's earlier pawn moves gain exactly one row. At least five pawn moves are required, so A has completed at least six turns before the cut. If its wall were after round four, its first four moves would be the north e-file steps to e5. There is no A contact before or on the fourth A turn. B would jump in reply on round four, contrary to J=0.

The wall must therefore be in the first four rounds, leaving A on e4 and B on e5 at the start of round five. Its placement could cut a center gap only at six or above. The edge e5–e6 is therefore open. A's required one-row gain on round five is impossible. The north neighbor is occupied, and the straight jump is available, precluding a diagonal through B. There was no earlier A wall.

If J=0 with no earlier walls, both pawns have the same checkerboard color at the start of every A turn by induction, so A's moves are ordinary. A has at most one action of slack and ends on e. It cannot take two lateral steps or a backward step, so each move is north along e. Again B would jump in round four. Consequently J=1 and a=t, with all earlier A actions gaining exactly one row. In the first four rounds this forces the ordinary north steps. After B jumps to e4, A's fifth action must be e6 because contact with B below A cannot produce a row gain. From then on the increasing gap permits only the ordinary north steps on this schedule.

Now b=9−t, with b≥2 because play has not ended. The hypotheses force t=6 or 7. From the resulting positions the only live gaps are as listed. Either flank cut leaves a lateral bypass to B's goal via the unaffected neighboring file. A retains its north route.

The gap-2 immediate cut and the e7/e2 cut are the Stage 47 seeds. The e6/e3 cut one edge farther down introduces a third seed up to horizontal reflection. The theorem classifies precisely the stated fast, on-file, open-sprint exits. Full-stock continuation is still required for these seeds and for exits outside the hypotheses.

[Stage 43](43-rear-wall-timing-correction.md) · [Stage 45](45-late-cut-tempo-and-upper-reply.md) · [Stage 47](47-sparse-low-cut-second-wall.md)

