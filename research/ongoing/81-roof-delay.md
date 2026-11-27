# Stage 81 — Shortest forced wins after the four pawn replies

Each of the four pawn replies to d8 in [Stage 80](80-roof-wall-repair.md) yields an A win in exactly nine half-turns under optimal play. B can prevent every A win through seven. When B replies to d8 with H(b,8), B can prevent A from winning through eleven half-turns. The eventual outcome after that wall is open.

For the four pawn entries, B can cover 104 of A's 105 opening choices with V(c,7) or H(b,8). The remaining choice is c8. B plays H(b,8) and answers every subsequent legal A move with one of V(b,7), V(a,7), or V(c,7). After the H(b,8) entry, V(c,7) and V(b,7) cover 101 of A's 102 opening choices. Against d7, V(c,7) leads to a second table with 98 A choices and four wall templates.

The verifier enumerates every legal A choice at each checked node. It checks B's wall geometry and both paths to the goal. For each final witness position, let $h$ be the number of remaining half-turns, with A to move, and let $g$ be the Manhattan separation between the pawns. A can traverse at most $2\lceil h/2\rceil-\lceil\min(h,g-1)/2\rceil$ edges. The pawns cannot become adjacent before the first $g-1$ actions have elapsed, and a jump traverses two edges. Later walls only delete edges. The checker establishes that the static distance to A's goal exceeds this bound.

[Verifier](81-verify-roof-delay.py) · [Coverage counts](81-roof-delay-check.json) · [Bounded seven-position search](frontier-roof-seven-results.json)
