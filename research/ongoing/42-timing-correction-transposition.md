# Wall preparation can move into the timing correction

Let a neutral wall leave all of file e open. A paired wall rule is independent of the pawn cells on file e if it chooses the same reply to an A wall at a given wall layout and stocks whenever both pawns are on file e. Lexicographic vertical pairing is such a rule. Its choice is legal on file e because both static routes are open.

**Transposition theorem.** Suppose an opening history consists of one or more neutral wall pairs using a fixed paired vertical wall rule independent of pawn positions on e, followed by the center-file pawn rounds (e2,e8), (e3,e7), (e4,e6). Under Stage 41 using that same wall rule for the correction and the waits, A can reach the identical state in the same number of turns.

Play the first A wall while B advances to e8. Play e2 and e3 while B advances to e7 and e6. Play e4. Exactly one A wall has been placed and e is intact. The Stage 41 correction now plays the first B wall from the original history. Next play the rest of the neutral wall pairs while B waits on e6 and A remains on e4. Every wall reply agrees with the original because its wall layout and stocks agree. Both routes stay open. The ordinary steps use the same open file as in the original history and have no contact. At the end the pawn cells, wall layout, stocks, and action order all agree. It follows that any full-rule continuation at or beyond that state carries over with the same bound.

## Application

Apply the theorem to the six neutral pairs in Stage 18 with lexicographic B walls, and then resume the prescribed pawn descent. A forces a win by half-turn 29 despite the early B advances in Stage 41. The checker replays the reordered prefix and compares the complete state before H(d,1) with the independently verified Stage 18 state. The first cut occurs at exactly the same half-turn. The theorem fixes the choice of wall rule. A wall rule using the corrected pawn position to choose a different wall remains available.

[Stage 41](41-advance-on-wall-turns.md) · [Stage 18](18-lexicographic-pairing-counterexample.md) · [Transposition verifier](42-verify-transposition.py) · [Output](42-transposition-check.json)
