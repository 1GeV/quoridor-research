# The third-roof preparation tolerates placements that preserve the candidate walls

Use the exact half-turn 18 position of Stage 56, with A on g7 and B on d3. The three horizontal walls on gap 8 leave the northern crossings open on a, b and c. Let the four candidate A walls be indexed by weights.

| Weight | Placement |
|---:|---|
| 1 | H(b,2) |
| 2 | H(f,2) |
| 4 | H(h,2) |
| 8 | V(a,3) |

The number for a set of used candidates is the sum of its weights. The augmented layout adds every unused candidate to the actual layout.

**Theorem.** A has a policy that wins by half-turn 37 provided every B wall during preparation preserves all edges within rows 7 through 9 and leaves the augmented layout geometrically compatible and connected. Once the sprint begins, B only needs to preserve the edges within rows 7 through 9. The hypotheses permit repeated B placements inside the preparation. If a lower B placement already puts B at ordinary distance six or greater at the next A turn, A may start the sprint without checking the augmented layout again.

## Preparation on the graph without B's new walls

The table specifies the next A placement by B's cell and the set of used candidates. On an A turn, first compute B's ordinary distance on the layout consisting of the four initial walls and the used A candidates. Whenever it is at least six, start the sprint. Otherwise use the table.

| Used candidates | B cells | Next placement |
|---:|---|---|
| 0 | d3 | H(b,2) |
| 1 | c3, d3, d4, e3 | H(f,2) |
| 3 | c3, d3, e3, f3 | H(h,2) |
| 3 | b3, c4 | V(a,3) |
| 7 | b3, c3, c4, d3 | V(a,3) |

The checker regenerates every ordinary B pawn reply and the option of staying on the same cell. At each such reply the row gap is at least two before B moves. All resulting A states either meet the distance bound or have a table entry with one more candidate placed. The augmented initial layout is connected and geometrically compatible.

## Lifting the table to actual placements

At a table decision, an A candidate still to be placed belongs to the augmented layout, so geometrical compatibility follows. The actual layout after playing that candidate is a sublayout of the augmented one. All 81 cells are connected on the augmented graph, so both goal routes exist on the actual graph. Placing the candidate leaves the augmented layout unchanged. A legal B placement preserves this condition by hypothesis and leaves B's pawn fixed, which is the stay option checked by the table. Every actual B pawn move is ordinary by the verified row gap, and its edge exists in the graph used in the table. Thus every actual move corresponds to a checked reply.

B's actual goal distance is at least the graph distance used by the table because its extra walls only remove edges. The verified condition therefore suffices for the Stage 56 sprint. At most four preparation moves and six sprint moves give the deadline. The same proof permits starting the sprint whenever the actual distance independently reaches six.

The connected augmented layout is a sufficient test of future wall legality. A lower wall which crosses H(f,2) is outside this test. For instance, after A places H(b,2), B can place V(f,2), protecting the f crossing of gap 2 against both horizontal placements that could close it. The actual layout remains legal, and the f crossing is usable. This is a concrete reply that needs a different preparation.

[Stage 56](56-third-roof-wall-race.md) · [Checker](57-verify-third-roof-lower-waits.py) · [Output](57-third-roof-lower-waits-check.json)

