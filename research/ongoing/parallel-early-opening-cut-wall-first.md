# A single pawn reply after `V(e,1)` at the first-turn `H(d,1)` cut

Start from the standard 9×9 opening. A plays `H(d,1)` on half-turn 1, leaving A at `e1`, B at `e9`, B to move, and reserves `(A,B)=(9,10)`. Choose `V(e,1)` for B on half-turn 2. Then **A has one pawn reply and 121 legal wall replies**. A prescribed B wall response covers the 121 wall replies with **61 exact continuation positions** at reserves `(8,8)`. The pawn reply `d1` is a separate continuation at reserves `(9,9)`. This gives 62 sufficient full-stock obligations for the chosen opening reply. [Previous pairing proof](parallel-early-opening-cut.md)

## The only pawn reply

`V(e,1)` is compatible with the cut. Static routes remain through `e1–d1–c1–c2` for A and through `e3–f3–f2–f1` on B's descent from `e9`. A's north edge and east edge are now closed. The west edge is open and B is too far away for a jump, so A's only pawn move is `d1`.

Among B's legal wall replies to the seed, `V(e,1)` is the unique one that removes a pawn move from A. The only wall that can delete `e1–f1` is `V(e,1)`. The only wall that can delete `e1–d1` is `V(d,1)`, which crosses the opening cut. Each other legal B wall leaves both `d1` and `f1` available.

## Covering the wall replies

From the previous 124-wall list, the new wall geometrically excludes itself and `V(e,2)`. The compatible placement `V(c,1)` isolates the two-cell component `{d1,e1}`, so the route rule excludes it. To show that all other placements are legal, retain all pairs from the previous 62-pair matching that contain none of these three slots. The matching used equal orientation and rank with anchors four files apart, plus `{H(a,1),H(h,1)}` and `{H(g,1),V(h,1)}`.

The exclusions remove three distinct pairs and leave 59 intact. The three newly unpaired slots are `V(a,1)`, `V(a,2)` and `V(g,1)`. Add `{V(a,1),V(g,1)}` and `{V(a,2),V(g,1)}`. This covers all 121 candidates with 61 pairs. When A chooses `V(g,1)`, B may use either added pair.

The walls in each pair are compatible with one another and with `H(d,1)` and `V(e,1)`. Each resulting four-wall graph is connected, so both orders are route-legal.

- **Two horizontal walls in the pair.** Rows 3–9 have full lateral connectivity and at least one vertical crossing at every intervening gap. `V(e,1)` splits each of rows 1 and 2 into a west segment on files a–e and an east segment on f–i. The west segment at row 2 retains a crossing to row 3 because two horizontal walls cut at most four of its five vertical edges. At gap 1, the three west crossings left by the cut are a, b and c. Closing all three would require `H(c,1)`, which is excluded, or the overlapping pair `H(a,1)` and `H(b,1)`. At either gap 1 or 2, closing all four east crossings would require `H(f,r)` and `H(h,r)` at that gap. The pair rule never chooses these together.
- **Two vertical walls in the pair.** The three vertical walls affect at most six rows. All files in rows 2–9 can reach a common unaffected row along open vertical edges. Every row-1 cell except `d1` and `e1` can step north. The two exceptions reach `c1` along `e1–d1–c1`, since `V(d,1)` and `V(c,1)` are excluded.
- **The mixed pair `{H(g,1),V(h,1)}`.** Each of rows 1 and 2 has three lateral segments on a–e, f–h and i. Each segment in row 1 connects to row 2 via a, f or i, respectively. All row-2 cells can go north to the fully connected row 3.

## Exact inventories and remaining obligations

After A plays a wall from a pair, B installs the other member. Either order gives the same four-wall set, A on `e1`, B on `e9`, A to move on half-turn 5, and reserves `(8,8)`. Each shared position can cover at most two of A's initial wall choices by equality after one further B placement. Therefore `ceil(121/2)=61` is the minimum in this form of reduction. The single pawn reply leaves A on `d1`, B on `e9`, B to move on half-turn 4, and reserves `(9,9)`.

A B-win proof using the prescribed replies would require a B win from each of those 61 wall positions and from the pawn position. Their values remain open. A proof using `V(e,1)` can also choose other B responses on individual wall branches. The two A pawn options after B's opening pawn replies remain legal in those branches, whose values are also open.

## Replay

The single-process checker uses the earlier graph helpers. It checks the opening walls, enumerates all A replies after `V(e,1)`, and replays both orders of every pair while updating the mover and reserves. It stops before half-turn 5 and writes no files. [Checker](parallel-early-opening-cut-wall-first-check.py)

```powershell
& 'python' -B 'parallel-early-opening-cut-wall-first-check.py'
```
