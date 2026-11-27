# Simultaneous protection with arbitrary pawn positions

In the standard 9×9 game, call a wall neutral if it does not delete a vertical edge of file e. To protect a gap r, make both H(d,r) and H(e,r) geometrically incompatible. Fix a set S of gaps. While A places only neutral walls, B replies to each with a neutral wall. Pawn rounds may intervene. No assumption about a pawn's file is needed.

**Theorem.** If any two indices in S differ by at least four, B can protect all of S by its 2|S|-th paired wall reply from the empty layout, assuming this many wall replies occur before game end and B has the stock. Each prescribed guard reply preserves the connected components of the board graph. In particular both routes are preserved for arbitrary pawn positions. The same conclusion holds for a pair r,s with s=r+3, r≥2, and s≤7.

## Two detour tests for a left attack

An open left attack H(d,r) has two neutral guards, H(c,r) and V(d,r). For a given gap r, choose a row k just outside its two rows. This can be k=r−1 if r≥2 or k=r+2 if r≤7.

- The horizontal guard H(c,r) deletes the c-file and d-file vertical edges at gap r. Use the open b-file vertical edge at gap r and the two horizontal chains b–c–d on rows r and r+1 to reconnect their endpoints.
- The vertical guard V(d,r) deletes the d–e horizontal edges on rows r and r+1. Use the d-file and e-file vertical edges between those rows and row k, and the horizontal edge d–e on row k, to reconnect their endpoints.

In each case, if the wall is compatible and the specified detour edges are open before its placement, they remain open afterward. They avoid both deleted edges. Replace each use of a deleted edge by the corresponding detour to see that all connected components are preserved.

The right attack uses the reflected construction across file e. Its guards are H(f,r) and V(e,r), with horizontal detours via file h and vertical detours through files e and f.

## One earlier wall per attack

For each attack, consider only neutral slots that can affect the compatibility of either guard, remove an edge of either detour, or install a guard. Call these slots relevant to the attack. If the board has at most one placed wall relevant to an unprotected left attack, at least one of its guards can be installed using the preceding tests.

Indeed, use V(d,r) whenever it is compatible and its detour is open. If the only relevant wall excludes this option, it must be either a vertical wall on the d–e boundary or a horizontal wall H(c,t) cutting the d-file rail between the chosen rows. All neutral geometric exclusions of V(d,r) are on that boundary. All neutral walls deleting an edge of the vertical detour have one of the two listed forms. The e-file rail cannot be cut by a neutral placement. A vertical wall on the d–e boundary does not affect the compatibility or the detour of H(c,r). If the reply is blocked by H(c,t), then t differs from r because the attack is still unprotected. This H(c,t) is compatible with H(c,r), and does not touch any edge of its detour at gap r. Thus H(c,r) is usable. The right attack follows by reflection.

## Disjointness and policy

For k=r−1, the relevant slots have row indices in [r−2,r+1]. For k=r+2, they have indices in [r−1,r+2]. For left attacks they are entirely in the a–d slot columns. For right attacks they are entirely in e–h. These bounds follow directly from the detours and compatibility. The left horizontal detour uses the b-file edge, whose possible neutral deletions have anchors a or b at gap r. Its horizontal edges have anchors b or c with starts within one row of r. The left vertical detour uses only d–e cross-edges and d/e rails. Its possible neutral deletions have anchors d for vertical walls and c for horizontal walls. The compatibility exclusions of the guards stay within the same bounds.

Choose k for each target so that the indicated row intervals are disjoint. If the targets are spaced at least four apart, use k=r+2 for every target except r=8. If r=8 is a target and another target is present, the earlier one is at most r=4. When it is r=4 use k=3 there, which separates the intervals. Its own separation from any earlier target would require an index at most zero, so there is no third target in this case. For a spacing-three pair with r≥2 and s≤7, choose k=r−1 for the lower gap and k=s+2 for the upper. The intervals then have endpoints r+1 and s−1=r+2 with no overlap. Out-of-board slot indices in an interval play no role.

After every paired turn, require that no placed wall is relevant to an unprotected attack. This holds initially. A can place a wall relevant to at most one unprotected attack. If it affects such an attack and leaves it unprotected, B immediately uses the one-wall detour argument to guard it. Otherwise B uses either guard at any unprotected attack. Each B guard is relevant to its own attack and to no other attack. The invariant is restored and at least one of the 2|S| attacks is eliminated in every pair until completion. After completion no additional guard is needed. Any subsequent legal wall placement preserves the geometric protection.

## Opening application and scope

This proves route-legal protection for multiple gaps when A's walls are neutral and its pawn can be anywhere. Examples include {1,5}, {4,8}, and {2,5}. On the Stage 16 prefix the B guard replies can replace the usual pairing replies until the goal is reached or protection is complete. The other pairing replies are available by Stage 16 because all e-file vertical edges remain open and total wall counts are unchanged.

Stage 33 already gives sharp geometric spacing of at least three when both pawns are on file e. The route-legal cases at distance three with a boundary gap are still open under arbitrary A pawn moves. So is simultaneous protection of three gaps with arbitrary pawn positions. A first live-route cut may occur before the relevant guards have been installed.

[Geometric spacing theorem](33-separated-guard-theorem.md) · [Single-gap verification](35-any-single-gap.md) · [Center-file prefix](16-first-central-wall.md)

Lean checks the abstract graph implication used in the detour tests. The slot geometry and guard selection are proved above. [Lean proof](parallel-guard-detours.lean) · [Verification log](parallel-guard-detours.log)

[Stage 37 completes the spacing-three cases](37-sharp-route-legal-guard-spacing.md)
