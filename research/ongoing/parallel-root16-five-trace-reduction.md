# Five attacker walls with four or five verticals

Against the canonical ten-wall defense, a turn-16 win in either split must have eight upward pawn moves and three lateral pawn moves distributed over at least two ranks. This holds for both normalized move orders. There are 896 remaining ordered pawn traces before geometry checks, comprising 448 with two lateral ranks and 448 with three. Each must still be tested at the actual attacker wall inventory and timing.

## Counting and timing

Normalize the attacker to e1. The previous 15-turn bound allows us to consider a win exactly on turn 16. Five wall turns leave eleven pawn turns. With the defender on rank 9, a diagonal can occur only on the goal move. Count its ordinary entry rung as one upward move. If R is the number of backward steps and L the number of ordinary lateral steps, then 2R+L=3. The possibilities are a retreat and one lateral, or three laterals without a retreat.

For a one-lateral trace, record the file of the first upward crossing of each gap. It changes once from e to d or f, including the possibility that the first crossing is already off e. Call the gap where the new file is first used p. Even when the attacker retreats and changes file below its previous highest rank, it must use the e-file at every earlier first crossing and the new file thereafter.

On any nonpivot gap 2 through 8 the defender attempts a stop on first arrival. A successful stop there closes the required rung permanently. The opening e2 exception itself closes the e-file at gap 2. After the highest rank advances, the policy never adds another stop at a lower gap. At the pivot the only possible successful stop covers the old file and leaves the new crossing open. Consequently every earlier defender placement is included in the top guard and this one optional pivot stop.

At a straight gap with file x, the triples of files ending and starting at x each provide a sufficient stop if their three rungs and both rows are intact. Each valid triple must be touched by an attacker wall or by the guard already at that gap. A horizontal wall cutting x cannot have been played yet. After removing the guard's contributions, a vertical can meet up to three requirements, one per gap, and a horizontal at most one. The two triples have disjoint interior file boundaries. The checker covers one outstanding requirement at a time, partitions completions by their earliest available covering slot, and adds compatible fillers up to the exact orientation counts. It permits an attacker-supplied guard.

For every retained set, temporarily superimpose the guard, possible pivot stop and all attacker walls, omitting any horizontal that cuts the rung currently under test. If a defensive wall covering x is compatible and gives both an attacker goal path from the first-arrival square and a defender goal path from each guard endpoint, the same wall passes both route tests on every actual prefix. Either choice made by the canonical lower-anchor rule will then close x. The checker found such a straight gap in all 16,464 one-lateral cases with four verticals and all 17,400 with five. Counts are trace/guard/layout combinations and can include repeated wall sets. [Checker](parallel-root16-five-one-lateral.mjs) · [One-lateral results](parallel-root16-five-one-lateral.jsonl)

## Three lateral steps on one rank

Here the budget precludes any backward step. There are eight possible ranks and eight ordered choices of left or right. The possible last rung is on b, d, f or h. Considering every guard that leaves this rung open gives 80 trace/guard pairs. Use each triple that fits on the board. At the lateral rank, superimpose every individually compatible stop covering a visited file and leaving the eventual exit open. Including mutually incompatible optional stops together only makes the subsequent goal-path test harder. A surviving route still certifies the stop on every real prefix.

The geometric filter left 5,674 of 6,200,454 combinations with four verticals and 4,370 of 2,048,440 with five. For each surviving combination the fixed-trace replay uses the existing full-rule engine in both move orders, with all five wall placements freely ordered and timed. It uses the actual canonical guard for that history. The corridor and replay checks share the local wall representation. [Geometric counts](parallel-root16-five-same-rank.jsonl) · [Exact checks](parallel-root16-five-same-rank-replay.jsonl)

The 20,088 fixed-trace replay calls found zero wins, in 2,976,695 search visits. Thus all three steps on a single rank are excluded in both splits.

A separate probe added a compatible fifth placement to previously observed four-wall outer-file winning layouts. It found no canonical win in the first 1,000 distinct resulting layouts per orientation split, allowing unrestricted pawn motion in both move orders. This is a bounded sample. [Probe](parallel-root16-five-nearby.mjs) · [Results](parallel-root16-five-nearby.jsonl)

Run the bounded checks in one process at a time.

```powershell
node --max-old-space-size=64 parallel-root16-five-one-lateral.mjs
node --max-old-space-size=72 parallel-root16-five-one-lateral.mjs --three-on-one-rank --replay
node --max-old-space-size=72 parallel-root16-five-nearby.mjs
```
