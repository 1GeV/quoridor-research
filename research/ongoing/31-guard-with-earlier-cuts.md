# Endpoint protection with arbitrary earlier cuts

Suppose the pawns are still in a nonterminal position. B is on file e and has a static route along e to row 1 at its first and second paired wall replies. Suppose neither A wall deletes e1–e2, but allow other e-file gaps to be deleted.

**Theorem.** B can use walls that leave all e-file edges unchanged to answer both A walls, preserve both static routes, and guarantee that every legal future board keeps e1–e2 open. This quantifies over all compatible A first and second placements outside H(d,1) and H(e,1), and all A cells that have routes at the corresponding wall reply. Intermediate pawn moves are arbitrary subject to the hypotheses. B must have sufficient remaining stock for the two replies.

The candidate guards and default first response V(d,1) are as in Stage 30. The full exceptions are V(d,1), H(d,2), and V(d,2) answered with H(c,1), V(f,1), H(g,1), and H(f,2) answered with V(e,1), and H(e,2) and V(e,2) answered with H(f,1). At the second reply choose a legal guard completing protection. If both attacks are already geometrically incompatible, choose any legal wall leaving e-file edges unchanged.

The independent verifier includes every first placement outside the two attacks, and verifies that the specified first reply preserves a route from every eligible A pawn cell. For each compatible second wall and each eligible A cell it checks existence of a second reply. It tests arbitrary e-preserving walls in the already protected case. Every candidate reply is e-preserving, so B retains its stipulated e-file route. The verifier covers 126 first slots, 15,152 second layouts, and 1,090,842 second-layout and A-cell cases. Future walls cannot restore compatibility with H(d,1) or H(e,1).

This allows the first two wall pairs on the Stage 29 prefix even when one or both A placements cut e behind B. Pairing those two wall actions instead of immediately advancing requires a small change to the race proof. Stage 34 gives this extension. The hypotheses still require B's live route to be open when the guards are played.

[Policy table](31-endpoint-guard-check.json) · [Verifier](31-verify-endpoint-guard.py) · [Output](31-endpoint-guard-verification.json)
