# Opening geometry and stock dominance pilot

The standard opening still has an unknown perfect-play outcome. This
pilot tests two ways to reduce the number of independent proof cases.

## One strategy for many wall layouts

Resume with the original pawn squares, A to move, and A having no walls
left. Suppose all eight edges of the central e-file and the edge d1–e1
remain open. B wins in at most 16 more half-turns. B moves toward e1
along the e-file, jumps straight when A is ahead, and jumps diagonally
to d1 when A occupies e1. That last diagonal is legal because a straight
jump goes off the board. B never needs a wall.

The independent Python checker allows every adjacent A move and both
types of jump whenever the geometry could allow them. This includes
all legal A moves on each eligible board. It unrolls 321 abstract
positions, checks that A never arrives first and gives the exact
upper bound for the abstract policy. B's advancing move is legal
in every eligible layout by the nine-edge condition.

For an explicit reachable family, take 48 slots with pairwise compatible
walls that leave the nine edges open. In zero-based array coordinates
with A at row 8, take vertical walls at all columns in rows 0, 2, 4, 6,
and horizontal walls at columns 0, 2, 5, 7 in rows 1, 3, 5, 7.
For every 20-element subset, A and B can alternate wall placements and
leave both pawns on their original squares. All wall orders preserve
the central file for both pawns. The family contains 16,735,679,449,896
layouts, or 8,367,840,705,576 after left-right reflection. A single
checked strategy covers them because the unused edges are irrelevant
to B's chosen moves. A can legally cut e1–e2 with a horizontal wall on the first turn; walls cannot be removed. These histories do not establish that B can force
the nine-edge condition against A from the initial position.

## Stock dominance in the opening

Compare equal wall layouts, pawn squares and side to move with different
wall reserves. The existing [Lean theorem](../WallStockDominance.lean)
transfers forced wins from adverse stocks to favorable stocks.

Through four half-turns no jumping is possible. On a square grid each
pawn step switches parity, so two distinct stock assignments at fixed
ply and with the same geometry first occur at ply four. There must be
exactly two walls on the board, and the two cases are that either player
spent both turns placing walls while the other pawn stepped out and
back. There are 7,952 legal pairs or 4,004 after reflection. The browser
rules replay both histories for every pair. Even if a search avoided
one case for every pair, it would remove at most 0.148% of the distinct
positions at ply four. The denominator uses just these two-stock cases
and the 2,714,333 distinct four-wall positions found using walls that
leave the central file open. A separate coordinate and bit-mask count
checks these numbers. This bound concerns this layer census. A selective
proof search can visit a different mix of positions.

The central straight path is the unique shortest path for each pawn
after any of 112 legal first walls. Across these boards the following
player has three different pawn reply sets and 112 different complete
reply sets. A shortest-path signature alone cannot be used as an exact
state key.

## Reproduce

From this directory, with Node.js 24 and Python 3.13:

```sh
node root-reserve-pilot.mjs ../../../vendor/rules.js > result.json
python -B verify-counts.py
node root-uniform-pawn-pilot.mjs
python -B verify-center-pawn-policy.py
```
