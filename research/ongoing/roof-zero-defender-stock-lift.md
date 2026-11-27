# Zero-opponent-stock tablebase lift

**Date:** 2026-11-27. This is a solver-reduction lemma, not a solved Quoridor opening or a result about any of the six full-stock frontier states.

## Theorem

Fix a contender W and an invariant region I of states. Suppose a lower arena has the same winner-terminal predicate and turn assignment as the full arena on I; every lower move by W is a legal full move; every legal full move by W's opponent from I is represented in the lower arena; and every relevant full transition preserves I. Assume full live states in I have at least one legal continuation. Then every finite W-win in the lower arena from an I state lifts to a finite W-win in the full arena with the same half-turn bound.

Lean verifies this as `lowerGame_sound_on` in [the source](roof-zero-defender-stock-lift.lean); the [compiler output](roof-zero-defender-stock-lift.log) reports only Lean's standard `propext` axiom.

## Quoridor instantiation and exact scope

Take I to mean that the defender has zero walls remaining. Let the lower arena retain only pawn actions for the contender. The opponent's full legal actions in I are already pawn actions, so the opponent's universal response quantifier is unchanged. The contender may still own walls in the full game, but can decline to use them; its selected pawn actions remain legal. Since neither side places a wall, the layout is fixed, so a fixed-board pawn-game rank certificate lifts to the full game at that state, regardless of the contender's unused reserve.

This only supplies a terminal-search cutoff **after** the defender has exhausted its wall stock. It does not let us lift the six certificates in the V(c,8) branch as currently recorded: those roots still have B=4 walls. It also does not adjudicate a state where the defender retains walls, nor does it cover wall placements that lead to a different fixed board unless a new pawn-game certificate is supplied for that board.

The theorem is a direct invariant-restricted refinement of the existing [general lower-game soundness rule](03-root-certificates.lean). Its practical next use is to certify fixed-board leaves reached after all defender walls have been spent, without incorrectly requiring the contender's stock to be zero too.
