# The lone `d1` reply forces another B wall

Consider the first three half-turns `A H(d,1), B V(e,1), A d1`. The exact state is A on `d1`, B on `e9`, B to move on half-turn 4, reserves `(A,B)=(9,9)`, installed walls `{H(d,1),V(e,1)}`. This is the single pawn continuation of the [61-pair wall-first reduction](parallel-early-opening-cut-wall-first.md). The 61 paired wall positions are separate.

**Result.** From this state A has a policy that wins by half-turn 23 unless B spends another wall by half-turn 22. A spends at most one additional wall, chosen from `H(b,1)` and `H(f,1)`. On the no-wall prefix, A's half-turn 5 can always be `c1`, irrespective of B's first pawn move. This rules out a pawn-only B solution of the exact state, even if B is granted cost-free waits until its first real wall. The result does not decide the full-stock value.

## Bounded certificate

The checker uses three wall layouts: the base and the base plus exactly one of the two candidate A walls. A chooses a legal pawn move, or can add one candidate wall from the base if both static routes survive. B can make any legal pawn move or wait in place. A's policy stops being prescribed at B's first real placement; the placement need not be one of A's two candidates.

The state for the bounded check is `(layout, A cell, B cell, mover, remaining half-turns)`, with 20 half-turns left at the root. A at row 9 is success. B at row 1 or a nonterminal position with no half-turns left is failure. At an A node take the disjunction over legal actions, and at a B node take the conjunction. Each successor uses one half-turn, so induction on the horizon verifies the test. The checker computes jumps from the graph: use the open straight continuation behind an adjacent opponent when possible, otherwise use open side exits from that opponent's square. Static wall-route tests ignore pawn occupancy.

B's first no-wall choices are `d9`, `e8`, `f9`, and the hypothetical wait on `e9`. The checker verifies the `c1` child after each. It then replays a deterministic winning policy over all real B pawn replies, checking 705 distinct timed nodes and confirming that the latest A finish is half-turn 23. The separate wait test adds only adversary options. Until B places a wall, every real history is therefore covered. Since half-turn 22 is B's last turn before the deadline, an actual B win would require a placement by then against this A policy.

## First-wall obligations and one concrete next case

The replay also records exact first-wall exits, including the pawns, installed walls, mover and reserves. All have A to move. For this specific policy there are 26,839 distinct exits with reserves `(9,8)` and 833 with `(8,8)`. These counts describe the strategy, not a minimal frontier. In particular, 121 of the exits occur immediately on half-turn 4 with pawns still on `d1,e9` and reserves `(9,8)`. Solving only one of these exits would not settle the `d1` continuation or the original opening cut.

On every immediate wall exit, A can still move to either `c1` or `e1`. `V(d,1)` crosses the cut; `V(c,1)` would trap A in `{d1,e1}` and is therefore illegal. No other wall can delete either of these two pawn moves. Neither pawn move is claimed to dominate the other.

The next single full-stock case worth testing is **B `H(b,1)` on half-turn 4**. It leaves A on `d1`, B on `e9`, A to move on half-turn 5, reserves `(9,8)`, and walls `{H(d,1),V(e,1),H(b,1)}`. A can only leave its part of row 1 by crossing at `a`, which requires three lateral moves first in the static graph. B can cross on `f`. The static distances are `(11,9)`. The legal answer **A `H(f,1)`** leaves the same pawns, B to move on half-turn 6, and reserves `(8,8)`. Only `a,h,i` have open edges across gap 1. A still crosses on `a` and B needs at least three lateral steps to reach any crossing, so the distances become `(11,11)`. This is a bounded replay, not a race proof: contact and both wall stocks remain live. For a B certificate using `H(b,1)`, the `H(f,1)` answer must be covered along with A's other legal replies.

## Reproduce

The single-process [checker](parallel-early-opening-cut-d1-check.py) imports the graph and placement helpers from the earlier two checkers. It does not modify them or write any files. It does not search beyond the first new B wall.

```powershell
& 'python' -B 'parallel-early-opening-cut-d1-check.py'
```
