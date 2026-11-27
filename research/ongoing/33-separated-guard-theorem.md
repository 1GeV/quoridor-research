# Spacing threshold for guarding several center-file gaps

Use the standard 9×9 wall slots. A neutral wall is one that leaves every file-e vertical edge open. To protect a gap in file e, make both horizontal placements cutting that gap geometrically incompatible. Consider paired wall turns in which A plays a compatible neutral wall and B replies with a compatible neutral wall. B may change its wall choice after observing A's placement. When both pawns are on file e at each wall turn, all compatible neutral walls also satisfy the route rule.

**Theorem.** Let S be a set of at most eight gap indices in {1,…,8}. If distinct indices in S differ by at least three, B can obtain permanent protection for all of S within 2|S| paired turns from the empty layout, if that many pairs are played. If S contains two indices at distance one or two, A can prevent permanent protection of those two gaps after at most two pairs. The negative claim applies with both pawns at their starting cells and keeps every file-e edge open. For example, B can protect gaps 1, 4, and 7 in six pairs on the positive domain.

## Sufficiency for separated gaps

For each target gap r there are two attacks, H(d,r) and H(e,r). The only neutral slots that conflict with an attack are its two guards. For H(d,r) they are H(c,r) and V(d,r). For H(e,r) they are H(f,r) and V(e,r).

For a fixed attack, the neutral slots that can affect the status of its guards, including installing the guards themselves, are these.

| Attack | Slots that can install or exclude H-type guard | Slots that can install or exclude V-type guard |
|---|---|---|
| H(d,r) | H(b,r), H(c,r), V(c,r) | V(d,r−1), V(d,r), V(d,r+1) |
| H(e,r) | H(f,r), H(g,r), V(f,r) | V(e,r−1), V(e,r), V(e,r+1) |

Ignore out-of-board indices. The columns within each row are disjoint. Between attacks, the combined slot sets are disjoint whenever the attacks are on different sides or their gaps differ by at least three.

After every completed pair, require that every unprotected attack has both of its guards still compatible. This holds initially. A's neutral wall affects at most one unprotected attack. If the wall installs a guard, that attack is already protected. If the wall instead excludes a guard of an unprotected attack, B installs its other guard. Otherwise B chooses any unprotected attack and installs either guard. By disjointness this move cannot exclude any guard of another unprotected attack. Each completed pair before the target is fully protected removes at least one attacker slot from consideration. The geometric result follows. Route legality under the file-e occupancy hypothesis follows by taking each pawn's vertical file-e route.

## Necessity for nearby gaps

For adjacent gaps r and r+1, use the Stage 32 construction translated from gaps 1 and 2. Any out-of-board case is omitted. A opens H(b,r). The three responses according to B's first wall are H(b,r+1) against V(d,r) or V(d,r+2), no extra wall if B placed V(d,r+1), and V(d,r+1) otherwise. Each case creates an open attack that has lost both of its guards forever. The same opening and responses cover the full stage with eight gap indices.

For gaps r and r+2, A opens V(d,r+1). This excludes the two V-type guards V(d,r) and V(d,r+2). At least one of s=r or s=r+2 differs from the slot row of B's first reply. A then installs H(b,s). That wall is compatible with both earlier placements because its only conflicts with a neutral wall are at its own gap. The remaining horizontal guard H(c,s) is now excluded. The attack H(d,s) remains compatible, because its only neutral guards were V(d,s) and H(c,s), neither of which has been placed.

Once both guards of a compatible attack have been excluded, no further neutral placement can make that attack incompatible. Thus A has prevented permanent geometric protection of the two-gap target. The argument applies even if B's second wall is chosen with knowledge of the obstruction.

## Scope

The positive policy is geometric and supplies actual legal wall replies as long as both pawns lie on file e when it is used. With a pawn elsewhere, route preservation requires an additional argument. The negative result concerns permanent geometric protection. A future geometrically compatible cutting wall still has to preserve routes, and B remains free to switch to pawn moves in the unrestricted game.

[Adjacent-gap construction](32-adjacent-guard-obstruction.md)
