# A reachable perfect-play draw with both wall stocks exhausted

In the standard two-player 9×9 game with ten walls each, there is a legal 34-half-turn history ending at a state from which each side has a strategy preventing the other side from reaching its goal row.

The first player A starts at e1 and aims for row 9. B starts at e9 and aims for row 1. A wall must preserve both static routes. Straight jumps take precedence over diagonal jumps according to the standard two-player rule. Victory is immediate at the goal row. Infinite play without a goal gives neither side a victory.

## History

Starting at the standard empty opening, keep both pawns at their initial cells and place the following walls, alternating from A. H(x,y) cuts vertical edges in columns x and its successor at row gap y. V(x,y) cuts horizontal edges at column gap x in rows y and y+1.

| Round | A | B |
|---|---|---|
| 1 | V(b,2) | H(e,2) |
| 2 | V(c,2) | H(h,3) |
| 3 | H(e,4) | V(f,6) |
| 4 | H(c,7) | H(h,5) |
| 5 | V(e,7) | H(b,4) |
| 6 | V(f,2) | V(a,8) |
| 7 | V(a,2) | V(h,4) |
| 8 | H(d,1) | H(f,1) |
| 9 | H(c,5) | H(f,8) |
| 10 | H(h,1) | V(h,2) |

Then move the pawns as follows.

| Round | A | B |
|---|---|---|
| 11 | d1 | e8 |
| 12 | c1 | e7 |
| 13 | c2 | e6 |
| 14 | c3 | e5 |
| 15 | c4 | d5 |
| 16 | d4 | d3 |
| 17 | e4 | d2 |

In round 16 B jumps over A from d5 to d3. The last state is (A at e4, B at d2, A to move), with zero walls left on either side. The verifier independently checks compatibility, route legality, and pawn moves throughout this prefix.

## Two safety certificates

The certificate gives a finite domain and a policy for each protected player. The domain for A contains 195 nonterminal rows, and the domain for B contains 234. Both contain the last state of the history. For either domain the verifier checks these conditions on every reachable row.

- On the protected player's turn, the policy supplies a legal move to another row or to that player's own victory.
- On the opposing turn, every legal move goes to another row or to the protected player's victory.
- The opposing player's victory does not occur in the domain.

Induction on the length of an arbitrary play prefix under the given policy proves safety against every opposing policy. Applying the proof twice establishes the draw. The JSON verifier runs with the prescribed Python 3.13 executable and assertions enabled. It reconstructs legal moves from the wall edges and uses neither the computed attractor labels nor their ranks. It independently checks 317 transitions for A's safety and 392 for B's safety.

For illustration, mutually safe policies can repeat the four-step cycle

    (e4,d2,A) → (e3,d2,B) → (e3,e2,A) → (e4,e2,B) → (e4,d2,A).

The full certificate covers departures, including A moving to d4 or f4 on the first turn. An infinite legal cycle alone gives no unilateral safety guarantee.

This history reaches the draw through cooperative play. A proof of a draw at the empty root would require a safety policy from the empty root for each side. The present result disproves the claim that every reachable fixed-wall layer with no reserves is decisive. Draw labels must be supported in any layer solver that uses arbitrary reachable leaves.

[Certificate](13-draw-certificate.json) · [Independent verifier](13-verify-draw.py) · [Verification record](13-draw-verification.json) · [Bounded witness search](13-draw-diagnostic.mjs)
