# An immediate live-route cut on file e

A first wall directly in front of B can be decisive even with both lateral exits open. The position below has A on `e6` and B on `e3` just after `H(d,2)`. With no A walls left, B wins in three turns via `f3 → f2 → f1`. With one A wall left, A can force a win by extending the cut with `H(f,2)` if B chooses `f3`. Both reserve counts occur after legal prefixes of the Stage 16/29 policy.

## Geometry and turn order

A aims for row 9 and B for row 1 on the standard 9×9 board. `H(d,r)` closes the vertical edges at gap `r` on files `d,e`. Consider a first cut of B's remaining `e` route of the form `H(d,b−1)` with B on `eb`. B moves immediately after the cut. Write the order of subsequent turns as `B1, A1, B2, A2, …`. The reflected geometry uses `H(e,b−1)` and the adjacent bypass on file `d`.

Stage 16 supplies the wall-pairing and descent prefix, and Stage 29 identifies the first cut of the remaining route as its exit. Stage 18 uses vertical walls to close both lateral exits at `e2`. The examples here have two open lateral exits at `e3`. [Stage 16](16-first-central-wall.md) · [Stage 18](18-lexicographic-pairing-counterexample.md) · [Stage 29](29-rear-central-cuts.md)

## A sufficient condition with zero A walls

Suppose `eb → fb → f(b−1) → … → f1` is open after the cut, A has no walls left, and A's current row `s` satisfies `s ≥ b+2` and `s+(b−1) ≤ 8`. B can follow the displayed path in `b` turns, with any B wall stock.

Before A's `j`-th reply for `1 ≤ j ≤ b−1`, B is in row `b+1−j`. Starting with `j=1`, induction gives A's row at least `s−(j−1)` at that time. The row gap is at least `s−b ≥ 2`, so A cannot make a straight or diagonal jump. After that A move, A's row is at least `s−j`, at least two rows greater than the row `b−j` of B's next destination. The first destination `fb` is also unoccupied since A starts in row `s ≥ b+2`. B uses only ordinary moves. A has at most `b−1` moves before the finish and reaches at most row `s+(b−1) ≤ 8`. The displayed example has `b=3` and `s=6`.

## A legal prefix for each reserve count

Start at `A=e1` and `B=e9` with ten walls each. Play these wall pairs in order.

| Pair | A | B |
|---|---|---|
| 1 | `H(c,6)` | `V(a,1)` |
| 2 | `H(f,6)` | `V(a,3)` |
| 3 | `H(c,7)` | `V(a,5)` |
| 4 | `H(f,7)` | `V(a,7)` |
| 5 | `H(c,8)` | `V(h,1)` |
| 6 | `H(f,8)` | `V(h,3)` |
| 7 | `V(b,1)` | `V(h,5)` |
| 8 | `V(b,3)` | `V(h,7)` |
| Optional ninth | `V(b,5)` | `V(b,7)` |

Each pair is geometrically compatible and keeps the whole `e` file open, which gives both pawns a static route during all wall pairs. Next play these five pawn pairs, with A first in each.

| Pawn pair | A destination | B destination |
|---|---|---|
| 1 | `e2` | `e8` |
| 2 | `e3` | `e7` |
| 3 | `e4` | `e6` |
| 4 | `e5` | `e4`, straight jump over `e5` |
| 5 | `e6` | `e3` |

A plays `H(d,2)` next, on half-turn 27 with eight pairs or half-turn 29 with the optional ninth pair. The cut is the first closure anywhere on file `e`. It preserves A's route `e6 → e7 → e8 → e9` and B's route `e3 → f3 → f2 → f1`. The local edges for `f2 → e2` and `e3 → d3 → c3 → c2 → d2` are open as well. The optional pair is remote from the cut. With it, reserves after the cut are `(A,B)=(0,1)` and the sufficient condition gives B a win by half-turn 34.

## One A wall suffices for a forced win in this position

Omit the optional pair to obtain reserves `(A,B)=(1,2)` just after the cut. For each gap `r=6,7,8` the walls `H(c,r)` and `H(f,r)` overlap the only two possible walls that would close the corresponding `e` edge, `H(d,r)` and `H(e,r)` respectively. Thus A's three northbound steps remain open under any B walls.

- **If B1 is any reply other than `e3 → f3`,** A plays `e7,e8,e9` on A1–A3. Since the cut prevents B from descending on its first turn, a finish in three ordinary moves requires one lateral step followed by two descents. The cut blocks gap 2 in both `d` and `e`, so the only such line starts with a step to `f3`. A B wall consumes a turn and cannot shorten a pawn path when there is no jump. A wins on half-turn 33.
- **If B1 is `e3 → f3`,** A1 is `H(f,2)`. This wall is compatible with `H(d,2)` and leaves B the static route `f3 → g3 → h3 → h2 → h1`. A keeps its protected route. Together the two walls close gap 2 at `d,e,f,g`. From `f3`, B needs at least two lateral steps to a file with an open crossing, plus two descents to row 1. A plays `e7,e8,e9` on A2–A4. B has only B2–B4 to make the four ordinary moves and A wins on half-turn 35.

For the jump check, both branches start with A in row 6 and B in row 3. In the first branch B's row after B1, B2 and B3 is at most 4, 5 and 6 respectively. Before each corresponding A move A is in row 6, 7 and 8, giving a gap of at least two rows. At each subsequent B turn A has advanced once, so B stays out of contact and the bounds follow inductively. In the extension branch B1 ends in row 3 and A1 leaves A in row 6. The same row bounds now apply after B2, B3 and B4. This excludes both straight and diagonal jumps and ensures that B never occupies A's next cell. The arguments allow any B reserve count.

A short Windows Python 3.13 audit checked both prefixes, the two paths through the cut, the protected edges, and the legality of `H(f,2)` after `f3`. For the zero-wall case it checked the route against all A pawn replies, reaching 4 and 9 distinct A cells after A1 and A2. For the one-wall case it checked all 3 legal pawn replies and 70 legal wall replies on B1, and verified that the static distance from `f3` after the extension is 4. The proofs above supply the turn and jump bounds. [Local rule checker used for the audit](12-verify-protected-path.py)
