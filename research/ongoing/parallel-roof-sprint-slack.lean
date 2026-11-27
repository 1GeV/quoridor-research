import Lean

namespace Quoridor.RoofSprint

-- The defender's last jump, if any, is itself a pawn action.
-- Its landing row is one-indexed and its goal is row 1.
theorem movesAfterLastJump (pawnMoves landingRow : Nat)
    (landingRowBound : 6 ≤ landingRow)
    (jumpAndOrdinarySuffix : landingRow - 1 + 1 ≤ pawnMoves) :
    6 ≤ pawnMoves := by
  omega

-- Either the whole trajectory is ordinary or the portion after the last
-- jump is ordinary. These alternatives supply the respective assumptions.
theorem defenderCannotFinish (aMoves bReplies bPawnMoves : Nat)
    (aDeadline : aMoves ≤ 7)
    (activeFirst : bReplies < aMoves)
    (spentWall : bPawnMoves + 1 ≤ bReplies)
    (finished : (6 ≤ bPawnMoves) ∨
      (∃ landingRow : Nat, 6 ≤ landingRow ∧ landingRow - 1 + 1 ≤ bPawnMoves)) :
    False := by
  rcases finished with ordinaryFinish | ⟨landingRow, high, suffix⟩
  · omega
  · have enoughMoves := movesAfterLastJump bPawnMoves landingRow high suffix
    omega

theorem recoveryFits (elapsed remaining : Nat)
    (elapsedBound : elapsed ≤ 7)
    (recoveryBound : remaining ≤ 7 - elapsed) :
    elapsed + remaining ≤ 7 := by
  omega

-- After each nonterminal reply, a policy must retain at least one A action
-- in its budget. Only observed upper-graph changes replenish that budget.
theorem defenderPawnBudget
    (aMoves bReplies bPawnMoves upperWalls : Nat)
    (activeFirst : bReplies ≤ aMoves)
    (timeAccounted : bPawnMoves + upperWalls ≤ bReplies)
    (aHasAnotherAction : aMoves + 1 ≤ 6 + upperWalls) :
    bPawnMoves ≤ 5 := by
  omega

theorem defenderCannotFinishWithWallSlack
    (aMoves bReplies bPawnMoves upperWalls : Nat)
    (activeFirst : bReplies ≤ aMoves)
    (timeAccounted : bPawnMoves + upperWalls ≤ bReplies)
    (aHasAnotherAction : aMoves + 1 ≤ 6 + upperWalls)
    (finished : (6 ≤ bPawnMoves) ∨
      (∃ landingRow : Nat, 6 ≤ landingRow ∧ landingRow - 1 + 1 ≤ bPawnMoves)) :
    False := by
  have budget := defenderPawnBudget aMoves bReplies bPawnMoves upperWalls
    activeFirst timeAccounted aHasAnotherAction
  rcases finished with ordinaryFinish | ⟨landingRow, high, suffix⟩
  · omega
  · have enoughMoves := movesAfterLastJump bPawnMoves landingRow high suffix
    omega

end Quoridor.RoofSprint

#print axioms Quoridor.RoofSprint.defenderCannotFinish
#print axioms Quoridor.RoofSprint.recoveryFits
#print axioms Quoridor.RoofSprint.defenderCannotFinishWithWallSlack
