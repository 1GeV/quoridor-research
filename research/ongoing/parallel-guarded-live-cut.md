# An endpoint-guarded live-cut loss

Kepler’s one-wall loss survives both legal Stage 31 second guards. Replacing only the first two B replies in Kepler’s eight wall pairs reaches a position on half-turn 27 where A has one wall left, e1–e2 is permanently protected, and B loses even with unrestricted play after the cut. Stage 34 leaves the later Stage 16 vertical replies open to choice. The same loss also occurs if those replies use the Stage 18 lexicographic order, after a one-wall repair to A’s prefix. [Kepler’s note](parallel-live-cut.md) · [Stage 31](31-guard-with-earlier-cuts.md) · [Stage 34](34-endpoint-guard-race.md)

## Reachability from the standard opening

Start at A = `e1` and B = `e9` with ten walls each. A plays first in every pair. The two schedules use the same guards.

| Wall pair | A, direct | B, direct | A, lexicographic | B, lexicographic |
|---|---|---|---|---|
| 1 | `H(c,6)` | `V(d,1)` | `H(c,6)` | `V(d,1)` |
| 2 | `H(f,6)` | `V(e,1)` or `H(f,1)` | `H(f,6)` | `V(e,1)` or `H(f,1)` |
| 3 | `H(c,7)` | `V(a,5)` | `H(c,7)` | `V(a,1)` |
| 4 | `H(f,7)` | `V(a,7)` | `H(f,7)` | `V(a,3)` |
| 5 | `H(c,8)` | `V(h,1)` | `H(c,8)` | `V(a,5)` |
| 6 | `H(f,8)` | `V(h,3)` | `H(f,8)` | `V(a,7)` |
| 7 | `V(b,1)` | `V(h,5)` | `V(b,1)` | `V(b,3)` |
| 8 | `V(b,3)` | `V(h,7)` | `V(h,7)` | `V(b,5)` |

Stage 31 prescribes `V(d,1)` after `H(c,6)`. It crosses the prospective `H(d,1)`. After `H(f,6)`, the only completing candidates are `V(e,1)` and `H(f,1)`. The former crosses `H(e,1)) and the latter overlaps it. Both are legal and leave the entire e-file open. The Stage 30 candidate order selects `V(e,1)` if used to break the tie. At each wall placement in the table, the whole e-file remains open as a static route for each pawn. [Stage 30](30-endpoint-guard.md) · [Stage 31 policy table](31-endpoint-guard-check.json)

The direct schedule keeps Kepler’s replies in pairs 3–8. With the optional lexicographic order by slot column then gap, B instead takes `V(b,3)` at half-turn 14, after A takes `V(b,1)` at 13. A’s original `V(b,3)` at 15 would reuse that slot. Substituting `V(h,7)` at 15 gives the first legal vertical reply `V(b,5)` at 16 and leaves the race below intact. Other neutral choices can change the branch earlier. For example, B can legally answer pair 3 with `V(f,7)` under either second guard. Both pawns still have their full e-file routes at half-turn 6, and the scheduled `H(f,7)` at half-turn 7 would cross that wall. The loss is certified for the two complete schedules in the table, in each case for either second guard. [Stage 16](16-first-central-wall.md) · [Stage 18](18-lexicographic-pairing-counterexample.md)

| Half-turns | A | B |
|---|---|---|
| 17–18 | `e2` | `e8` |
| 19–20 | `e3` | `e7` |
| 21–22 | `e4` | `e6` |
| 23–24 | `e5` | `e4`, straight jump from `e6` over `e5` |
| 25–26 | `e6` | `e3` |

All other pawn moves in the table are ordinary steps. A plays `H(d,2)` on half-turn 27 with B on `e3`. This is the first e-file cut and it closes B’s live edge e3–e2. The reserves are now (A, B) = (1, 2). A has the route `e6 → e7 → e8 → e9`. For each gap r = 6, 7, 8, `H(c,r)` overlaps the attack `H(d,r)` and `H(f,r)` overlaps the attack `H(e,r)`. These are the only attacks on the three edges of A’s route. B’s route after the cut is `e3 → f3 → f2 → f1` with `V(e,1)`, or `e3 → f3 → f2 → e2 → e1` with `H(f,1)`. In the latter case `H(f,1)` closes f2–f1 but leaves f2–e2 open.

## Forced play after the cut

Write B1, A1, B2, A2, … for half-turns 28, 29, 30, 31, …. B1 can step to `d3`, `f3`, or `e4`, or place a legal wall.

- **If B1 does anything except step to `f3`,** A plays `e7,e8,e9` on A1–A3 and wins on half-turn 33. B has three turns before then. From row 3 a three-turn finish without a jump requires an initial lateral step followed by two descents. Only `f3` could start such a finish because `H(d,2)` closes the gap-2 crossings on d and e.
- **If B1 steps to `f3`,** A can play `H(f,2)` on half-turn 29 under either guard. The extension is compatible and leaves A’s route intact and B the route `f3 → g3 → h3 → h2 → h1`. Gap 2 is closed on d, e, f, and g. B needs at least two lateral steps to cross gap 2 and at least two descents to reach row 1. A plays `e7,e8,e9` on A2–A4 and wins on half-turn 35, before B can take a fourth turn from `f3`.
- **With `H(f,1)` as the second guard,** A can play `e7,e8,e9` immediately in every branch and win by half-turn 33, keeping its last wall. After `f3`, the direct three-turn finish fails at f2–f1. The displayed detour via `e2` takes four B turns. With `V(e,1)` as the second guard, the unextended line `f3,f2,f1` beats A’s immediate sprint on half-turn 32, so Kepler’s extension still matters on that reply.

For the jump check, when A starts the sprint immediately, the row gap before B’s j-th turn is at least three. A has taken j−1 forward steps and B has gained at most j−1 rows. B therefore has no jump and the gap is at least two after its move or wall, so A has no jump or occupied destination. This proves the bound inductively. In the extension branch B1 leaves B on row 3 and A1 leaves A on row 6. The same induction starts at B2 and runs through B4. Later B walls can only remove ordinary moves and cannot block A’s protected edges.

## Independent check

The checker replays every placement and pawn move from the standard start, tests both static routes at each action, and classifies the moves on half-turns 17–26. It verifies the legal second-guard candidates, the lexicographic replies and collision, the first live cut, the protected northbound edges, and the shortest B route lengths before and after `H(f,2)`. For each complete prefix it checks all three B1 pawn moves and all legal B1 walls (70 with `V(e,1)` and 69 with `H(f,1)`). For later B turns it enumerates ordinary moves on the frozen board and grants unrestricted waits to cover legal wall replies. It checks row separation at every reached pre-finish position and verifies A’s finish on half-turn 33 or 35. [Python checker](parallel-guarded-live-cut-check.py)

Stage 34 gives a guarantee up to the live cut and leaves the continuation at that state open. These branches show that the remaining obligation can be losing despite endpoint protection. The designated gap here is gap 1 throughout. The attack is at gap 2, which Stage 35 can protect if selected in advance as the single target. [Stage 34](34-endpoint-guard-race.md) · [Stage 35](35-any-single-gap.md)
