# Counterwalls after the c-file roof replies

**Scope.** This checks only the exact two Stage 84 positions after B's half-turn-34 reply V(c,7) or V(c,8), with A at d8 and B at h4. It makes no claim about the eventual local game value or the standard opening.

The common legal history is:

| Half-turn | A | B |
|---:|---|---|
| 1–10 | e2, e3, e4, e5, e6 | e8, e7, e6, e4, e3 |
| 11–18 | H(d,2), e7, f7, g7 | d3, H(d,8), H(f,8), H(h,8) |
| 19–26 | H(b,2), H(f,2), V(a,3), H(h,2) | d4, d3, e3, f3 |
| 27–32 | g8, f8, e8 | g3, h3, h4 |
| 33–34 | d8 | V(c,7) **or** V(c,8) |

The complete histories are also replayed action-by-action from the empty standard board by the verifier. At both roots the legal A pawn choices are exactly d7 and e8. Their exact static A distances to row 9 are:

| B's wall | After A d7 | After A e8 |
|---|---:|---:|
| V(c,7) | 5 (shorter) | 7 |
| V(c,8) | 3 (shorter) | 5 |

So d7, not e8, is the strict shortest-distance choice in the V(c,8) position; e8 is included as the other requested candidate.

## Checked counterwalls against these starts

Each listed B wall is legal after A's named pawn move and preserves both static goal routes. It raises A's shortest static distance by four, cutting every path that attained the earlier distance. B's own static distance remains 12.

| Initial B wall | A pawn start | B counterwall | A distance before → after |
|---|---|---|---:|
| V(c,7) | d7 | H(d,6) | 5 → 9 |
| V(c,7) | e8 | V(c,5) | 7 → 11 |
| V(c,8) | d7 | V(c,6) | 3 → 7 |
| V(c,8) | e8 | V(c,6) | 5 → 9 |

This is a concrete obstruction to simply following the shortest route after the first pawn step: even a legal wall that preserves both players' routes can erase all routes of that old length.

## Exhausting a small repair certificate class

After each counterwall, I enumerated every legal A wall on the next turn. There were 92, 93, 97 and 97 such placements in the four cases. For every candidate repair wall, B has a legal reply—g4 in all but two candidates per case, where it is i4—after which the existing exact search finds no pawn route of at most eight moves whose next edge is protected against every later legal wall.

This exhausts the following *certificate shape*: one A repair wall, then a fixed pawn-only suffix immune to all subsequent legal walls. It is **not** a refutation of a winning strategy. A may adapt its pawn route after g4/i4, place a second wall later, or use a route that is not globally wall-immune. The capped full-rule searches and their “unknown” results in Stage 84 remain the correct status of the game outcome.

[Replay/search checker](roof-vc7-vc8-counterwall-check.py) · [Machine-readable replay](roof-vc7-vc8-counterwall-check.json)

