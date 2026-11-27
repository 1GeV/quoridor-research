# The first-turn `H(d,1)` live cut

Start at the standard opening and let A play `H(d,1)` on half-turn 1. A is at `e1` aiming for row 9, B is at `e9` aiming for row 1, B is to move, and the reserves `(A,B)` are `(9,10)`. This is a no-correction exit of the Stage 43 policy in the Stage 44 frontier. Both pawns may use their full legal move sets once a continuation position is reached. [Stage 43](43-rear-wall-timing-correction.md) · [Stage 44](44-first-live-cut-frontier.md)

## A pairing of all 124 wall replies

`H(x,r)` deletes the two vertical edges between rows `r` and `r+1` in files `x` and its successor. `V(x,r)` deletes the two horizontal edges between those files in rows `r` and `r+1`. Of the 128 slots, the only ones geometrically incompatible with the installed `H(d,1)` are `H(c,1)`, `H(d,1)`, `H(e,1)`, and `V(d,1)`.

Pair the remaining slots at the same orientation and rank by exchanging the anchor files `a↔e`, `b↔f`, `c↔g`, and `d↔h`. Keep every pair whose two members are available. Pair the four unmatched slots as `{H(a,1), H(h,1)}` and `{H(g,1), V(h,1)}`. This partitions the 124 slots into 62 pairs. In every pair the two walls are compatible with one another and with the cut. The four-file offset gives this directly for the ordinary pairs. The exceptional horizontal walls are separated, and the mixed pair has distinct anchors.

In fact, after installing the cut and either pair, the entire pawn-ignored board graph is connected.

- With two further horizontal walls, each row is connected along its full width. At any gap the three walls together delete at most six of the nine vertical edges, so consecutive rows connect.
- With two vertical walls, all cells in rows 2–9 connect along their files to a row unaffected by either vertical wall. Such a row exists because the two walls affect at most four rows. Every row-1 cell outside `d1` and `e1` has its north edge. The edge `d1–e1` survives because `V(d,1)` is excluded. For both exits `c1–d1` and `e1–f1` to be closed, the two walls would have to be `V(c,1)` and `V(e,1)`, whose anchors are only two files apart.
- For `{H(g,1), V(h,1)}`, all cells in rows 2–9 connect via row 3. In row 1, `a1` through `h1` connect along the row and can enter row 2 at `f1`. The edge `i1–i2` also survives.

Deleting walls from any of these layouts preserves connectivity. Thus each of the 124 slots is legal as a single reply to the cut, and after that reply its partner is legal. This legality argument works for any pawn locations. At the opening seed, B also has the three ordinary moves `d9`, `e8`, `f9`.

## Full-stock continuation obligations

The invariant is equality of the installed wall set, both pawn positions, the mover, and both reserves after swapping the order of the two placements. Future move sets and outcomes then agree. Each pair can cover at most two first wall choices by this two-placement argument, because the first wall must be one of the two newly installed walls in the common position. Thus 62 is the minimum number of common positions for this form of coverage.

| Goal and prefix | Chosen response on a wall branch | Position shared by the two orders | Sufficient full-stock obligations |
|---|---|---|---|
| Prove A wins at the seed | After B's first wall, A installs its partner | `A=e1`, `B=e9`, B to move at half-turn 4, reserves `(8,9)` | 62 paired positions plus the three direct B pawn replies, where A is to move with `(9,10)` |
| Prove B wins by choosing one fixed opening pawn reply `b ∈ {d9,e8,f9}` | After A's next wall, B installs its partner | `A=e1`, `B=b`, A to move at half-turn 5, reserves `(8,9)` | 62 paired positions for that choice of `b`, plus the two A pawn replies `d1` and `f1`, where B is to move with `(9,10)` |

These are sufficient obligations for the displayed response choices. For an exact criterion on the wall branches, allow **all** route-legal pairs, and retain the pawn options at the responding turn. A first wall choice is covered exactly when the responder has a winning pawn reply or some legal partner wall whose common successor is winning for the responder. The fixed matching prescribes one such candidate at each wall choice. The values of the listed positions, the possible need for other partners or pawn responses, and B's alternatives that start with a wall remain open. For a Stage 43 B proof, one winning B reply at this exit would suffice here, and the other frontier exits carry separate obligations.

The ordinary left–right board reflection takes the installed `H(d,1)` to `H(e,1)`. The latter overlaps the former and cannot appear in a descendant of this seed. Identity and left–right reflection are the two square-board symmetries preserving both labeled goal rows. The pairing above therefore uses exact state equality after both placements.

## Replay against a distance-only reduction

Consider `B: V(d,2)` and `B: V(e,2)` as alternative opening replies to the cut. In both cases A is to move with the same pawn locations, reserves `(9,9)`, and static shortest distances `(9,9)`. A has the same pawn replies `d1` and `f1`. A can play the **same legal wall** `H(f,2)` in either position, with the following effect.

| B's wall on half-turn 2 | A's wall on half-turn 3 | Static distances `(A,B)` afterward |
|---|---|---|
| `V(d,2)` | `H(f,2)` | `(10,9)` |
| `V(e,2)` | `H(f,2)` | `(10,10)` |

Before `H(f,2)`, A can take `e1–f1` and climb straight up `f`. B can descend `e` and switch to `f` in row 4, then descend to `f1`. Each pawn needs at least eight vertical edges and one lateral edge. After `H(f,2)`, A needs at least two lateral edges, because `d1–d2` and `f2–f3` are closed. The west route through `d1,c1` then straight up `c` attains ten. With `V(d,2)`, B can descend via `e2,f2,f1`, attaining nine. With `V(e,2)`, B cannot finish on `d` with only one lateral move because `d2–d1` is closed. B cannot finish on `f` with only one lateral move either. The transfer from `e` to `f` in rows 2 and 3 is blocked, and any higher transfer meets the cut at `f2–f3`. Descending to `e2` and taking `d2,c2,c1` attains ten. The displayed routes also witness legality in both replays.

Thus pawn locations, mover, reserves, and the two current static distances do not determine even the next distance pair under a common legal action. An exact reduction based on that signature would need more state information. The replay makes no claim that the two positions have different perfect-play values.

## Reproduce the check

The standalone checker tests compatibility and connectivity of the 62 paired boards and replays the two three-ply histories using breadth-first graph distances. It runs in a single process and writes no files. [Checker](parallel-early-opening-cut-check.py)

```powershell
& 'python' -B 'parallel-early-opening-cut-check.py'
```
