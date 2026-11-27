# Pass-closed pawn certificates and hidden-wall branches

**Date:** 2026-11-27. **Scope:** the six exact states after A:d6 and one of B's listed V(c,8)-branch route cuts. In each state A is at d6, B at g4, actual reserves are (4,4). This covers a strict subset of B's subsequent legal walls; it is not a full-stock win from any of the six states.

## Pass-closure theorem

Take a fixed wall layout and a finite rank-decreasing A pawn-only strategy certificate. Suppose that at every B-to-move state in the certificate, the same pawn pair with A to move is also A-winning and has strictly smaller tablebase rank. Extend the lower game by adding a B-pass action that leaves both pawns and the layout fixed and transfers the turn to A. Then the same A policy is a finite winning strategy in this pawn-or-pass game: ordinary A and B pawn transitions decrease the fixed-board tablebase rank, and B-pass transitions decrease it by the additional pass-closure hypothesis.

For the six stored tablebase policies, I exhaustively checked every B node and its same-pawn A-to-move state. All 1,083 pass transitions decrease rank. The generated certificates include these pass successors and every B pawn reply. An independent verifier checked 2,484 positions and 4,834 transitions, after replaying each full-stock history.

## Lifting pass actions to hidden walls

For each root certificate rank N, form the standard N-ply pawn-move inspection envelope from that exact board and pawn pair. It includes all edges read by the pawn generator, including edges used to test straight-jump priority, over a relaxation that permits stays and unrestricted open two-edge jumps. A compatible wall whose deleted-edge footprint is disjoint from this envelope cannot change any pawn action in any certified continuation of length at most N. Its B turn therefore projects exactly to the pass action above. A sequence of such walls remains outside the same envelope; walls only delete edges and compatibility can only remove future placements. Legal route-preserving walls are a subset of the compatible hidden slots counted here.

Consequently, from each exact full-stock state A wins within its listed pawn-tablebase bound against every B pawn move and any sequence of B wall placements that are all hidden relative to that root's envelope. A uses no walls. This discharges the hidden-wall class, not the visible-wall class.

| First B route cut | Pawn bound N | Compatible slots | Hidden slots | Visible slots |
|---|---:|---:|---:|---:|
| H(c,5) | 17 | 92 | 14 | 78 |
| H(d,5) | 21 | 91 | 6 | 85 |
| V(c,4) | 19 | 92 | 14 | 78 |
| H(b,7) | 15 | 91 | 16 | 75 |
| H(c,7) | 13 | 92 | 16 | 76 |
| H(b,8) | 15 | 92 | 16 | 76 |

The wall types and exact histories are in the verification JSON. The counts start from the exact root pawn pair. An earlier replay used the final visited pawn pair for this calculation. The rank proof is unchanged. For all six states, B's visible wall replies remain universal obligations. Stage 85 tests a finer family of wall masks.

## Full-stock follow-up and limits

A separate pawn-tablebase wall-closure probe for H(c,7) tries the stronger condition that after every B wall, the fixed-board pawn game remains A-winning; its global rank is `tableRank + C·(B walls remaining)`, where C exceeds every fixed-board table rank. With a 4,000-layout / 60,000-state cap it examined 4,000 layouts and 4,650 states without finding a non-A tablebase child, then stopped at the layout cap. This is **not** a certificate: visible wall branches remain unsearched. [Probe](roof-vc8-hc7-wall-closure-result.json) · [Bounded generator](roof-vc8-hc7-wall-closure.mjs).

Artifacts: [pass-closed strategy certificates](roof-vc8-hidden-wall-pass-certificates.json) · [independent strategy/envelope verifier](roof-vc8-hidden-wall-pass-verify.py) · [verification output](roof-vc8-hidden-wall-pass-verification.json) · [generator](roof-vc8-hidden-wall-pass-certificates.mjs).
