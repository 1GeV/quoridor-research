# Two replies protect any specified single center-file gap

Fix an index r in {1,…,8} and designate the edge er–e(r+1). Start from an empty wall layout. A has reached at most its second wall placement, and neither of its first two placements cuts the designated edge. Assume B is on the center file with an open route along that file to row 1 when each wall reply is due. B has a wall available on both occasions.

**Theorem.** B can pair both A placements with walls that leave every center-file vertical edge unchanged. Both replies preserve the two current static routes. After the second reply, every future legal wall preserves er–e(r+1). A may place walls cutting any other gap, and A's pawn can be off the center file. B's first paired placement can be chosen using the first A wall slot and r alone.

## Certificate and verification

The two attacks on gap r are H(d,r) and H(e,r). The candidate guards against H(d,r) are H(c,r) and V(d,r). Against H(e,r) they are H(f,r) and V(e,r). The certificate gives one first B reply for each r and each of the 126 A wall slots outside the two attacks.

The verifier reconstructs the set of cells with an A route to row 9 in each board as an 81-bit set. It checks that each prescribed first reply preserves the full set of eligible A cells from the preceding layout. It then generates every compatible second A wall outside the two attacks. For every such layout, take the union of A's route-preserving cell sets across all permitted second B replies that block the attacks. A permitted reply is one of the four guards if an attack remains compatible. If both attacks are already geometrically incompatible, any compatible wall preserving file e can be used. The verifier checks that the union contains all cells that have a route before B's reply. B's own route is preserved because all replies leave file e's open edges unchanged. After both attacks become incompatible, later placements preserve this geometric obstruction.

The independent verifier checks 1,008 first-wall cases and 120,509 second-wall layouts. The second-wall checks collectively cover 8,676,294 layout and A-cell pairs. They include eligible cells and wall actions without needing a pawn-history reachability assumption between the two replies. The theorem therefore applies to arbitrary legal intervening pawn play satisfying the premise about B's route.

The target gap is fixed before B's first reply. Stages 32–33 address simultaneous protection of multiple prespecified gaps. The remaining standard-root obligation is to handle cases in which a live gap is cut before its guards are installed, or in which A cuts a different live gap.

[First-reply table and generator output](35-guard-single-gap-diagnostic.json) · [Independent Python verifier](35-verify-single-gap.py) · [Verification output](35-guard-single-gap-verification.json)
