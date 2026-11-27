# Reflection extends to every wall that preserves middle-row edges

Use the standard opening with A aiming for row 9 and B for row 1. Let F(x,y)=(x,10−y). Call a vertical wall central if it deletes a horizontal edge of row 5. In the usual coordinates V(c,r) deletes the horizontal edges crossing from column c to c+1 in rows r and r+1, so the central vertical walls have r=4 or r=5.

**Theorem.** B can legally mirror A's pawn and wall moves from the root up to the first A central vertical wall or first A pawn move entering row 5. In the latter case B can jump to row 4 in the same file. At this contact exit the wall slots are symmetric under F, every row-5 edge is open, the reserves are equal, and A is to move. A remains unable to win throughout an infinite mirror prefix.

## Geometry and pawn moves

Before a wall turn under the mirror policy, the layout is exactly F-invariant, no vertical wall touches row 5, and B is at F(a) with a below row 5. A legal wall's reflection is compatible with the old layout by symmetry. The new pair is geometrically compatible. The two slots of a horizontal pair lie in different row gaps. The two members of a reflected noncentral vertical pair delete edges in disjoint sets of rows. Equal stocks furnish B's wall.

In a pawn turn before contact, the pawns have row separation at least two. A's move is therefore an ordinary step. If its destination stays below row 5, the reflected ordinary step is legal and leaves the pawns in symmetric positions. If A enters row 5 in file c, it enters from (c,4). B starts on (c,6), the approach edge (c,6)–(c,5) is open by symmetry, and the landing edge (c,5)–(c,4) is the one A just used. B can make the straight jump. The invariants follow inductively from the empty opening.

## Route preservation under a paired wall action

The lower half graph is the induced graph on rows 1–5 and the upper half graph the induced graph on rows 5–9. Every wall under consideration deletes edges of exactly one of these half graphs. This includes a horizontal wall across gap 4 or 5. The two halves share the intact row-5 path.

Let G' be the board after A places a legal noncentral wall w. Suppose first that w changes the lower half. Since A can still reach row 9, truncate a route from A at its first middle-row vertex u. This gives a lower-half path from A to u. Since B can still reach row 1, take the suffix of a B route from its last middle-row vertex v to row 1. This gives a lower-half path from v to a row-1 vertex g. After B places F(w), this lower half is unchanged and the upper half is precisely its reflected copy. A can go to u, follow row 5 to v, and follow the reflected path from v to F(g) on row 9. Reflecting this entire assembled path gives B's route to row 1. Thus B's wall is legal even when either half contains disconnected regions. If w changes the upper half, interchange the halves and the pawns in the argument, or apply F to G' first. The legality assumption always supplies both truncated paths in the modified half.

## Scope and sharpness of the reflection rule

Reflecting V(c,4) gives V(c,5), and the two share the same edge in row 5. For instance either slot is legal as A's first wall on the empty board, while its exact reflected reply is geometrically illegal. Thus the restriction is sharp for universal exact slot reflection. Also any symmetric compatible wall set must exclude these slots, since it would have to include both members of the conflicting pair.

The result reduces the standard-root B safety problem for this prefix to two exit families. The first consists of all first central vertical placements by A, where B is to move. The second consists of all contact exits on reflected layouts whose row 5 is intact, where A is to move. The latter now includes noncentral vertical walls. The zero-reserve proof for purely horizontal layouts uses lateral edges away from row 5, so its hypotheses still need to be checked separately. If both exit families have B safety continuations, the theorem gives B safety at the root. For B victory a further argument must handle infinite histories inside the prefix.

[Purely horizontal version](21-horizontal-reflection.md)

The path splicing implication is checked in Lean 4.32.0 with Mathlib. The geometric truncation argument above supplies its inputs.

[Lean source](25-reflected-route.lean) · [Verification log](25-reflected-route.log)
