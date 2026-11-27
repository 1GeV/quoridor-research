# A wall budget and legal upper reply for the late cut

Use the standard opening with the Stage 43 B policy. Consider the first A live cut, before any correction has been used. Assume the whole e-file is intact immediately before the cut. Let the pawns' rows at the cut be a for A and b for B, with a+b≥9. Then A has spent at most one wall before the cut. If B has already made a straight jump, A has spent no earlier walls.

In particular, suppose A is on e6 and B is on e3 at the first live cut, and A plays H(d,2) or H(e,2). B has a legal reply on gap 8, either H(d,8) or H(e,8). This reply interrupts the protected center sprint used in Maxwell's witness. The sharp e7/e2 variant with H(d,1) or H(e,1) has the same legal reply.

## Wall budget

Number rounds starting with the first turn. The cut is A's action in round t. Before this action B has never retreated. During a retreat A at e1 would need both bottom e-file edges for its static route, so a live cut would be illegal. Every previous B action has been a descending ordinary step or a straight jump. Let J be the number of such jumps before the cut. Then b=10−t−J.

A forward jump means a strict gain of two rows. Stage 41 proves that the earliest possible A forward jump before any correction is in round five. Suppose A makes a forward jump before the cut. Let j be the round of its last forward jump and let J' count B's straight jumps before that round. A lands on row 11−j−J'. Every subsequent A turn before t gains at most one row. This gives

    a ≤ 11−j−J' + (t−1−j) = 10+t−2j−J'.

If j≥6 then a≤t−2 and b≤10−t, contradicting a+b≥9. If j=5 and J'≥1 then a≤t−1 and b≤9−t, again a contradiction. The remaining possibility is j=5 and J'=0. The jump would start on e4, with B on e5 at the start of round five. B was on e6 before its fourth reply. The first four A turns must have included three ordinary steps to e4 and one wall. Before A's fifth turn there was no contact on A turns, by the initial center-file timing. If A had made four ordinary steps, alternating checkerboard colors would put A on the same color as e1, which e4 does not have. Thus A would meet the correction condition immediately before B's fourth reply. File e was intact then by the hypothesis at the cut and monotonicity of edge deletion. This contradicts the absence of a correction.

A has therefore never made a forward jump. Reaching row a needs at least a−1 pawn moves. At most t−a of the first t−1 A actions were walls. Using a+b≥9 and b=10−t−J gives t−a≤1−J.

## Legal upper reply

The first cut at gap 1 or 2 does not affect either candidate at gap 8. The sole possible earlier A wall was neutral. Among neutral walls, only H(c,8) and V(d,8) conflict with H(d,8), and only H(f,8) and V(e,8) conflict with H(e,8). The lists are disjoint. At least one upper candidate is geometrically compatible.

The route test has a local witness for each pawn. At a cut H(d,r), a west bypass crosses gap r in file c, and an east bypass crosses in file f. Each starts and ends on e in rows r and r+1, using lateral edges within these two rows. For H(e,r), use d and g instead. For a particular cut these bypasses lie on opposite sides of e, with their vertical crossings three files apart. One neutral wall can hit at most one of the two bypasses. The other center edges used by the route remain open. B can thus bypass the lower cut towards e1, and A can bypass the upper cut towards e9. Their bypass strips have disjoint rows, so the upper wall is legal for both pawns. Both pawns have the specified routes even if the other occupies a square on a route.

This guarantees a legal way to break the prescribed sprint with one wall in the specified positions. A may switch routes, and the winner after the cut remains undetermined by this argument. The wall budget depends on the intact-file prefix and absence of a correction, with the separate Stage 44 count applying after a correction.

[Stage 43](43-rear-wall-timing-correction.md) · [Stage 44](44-first-live-cut-frontier.md) · [Maxwell's guarded loss](parallel-guarded-live-cut.md)

