import Mathlib.Combinatorics.SimpleGraph.Connectivity.Connected

namespace QuoridorMiddle

open SimpleGraph

variable {V : Type}

/-- The midline need only join the two attachment points. The same lower
    half supplies both attachments once its reflected copy is installed. -/
theorem reflectedRoutes
    {lower board : SimpleGraph V}
    (copy : lower →g board) (embed : lower ≤ board)
    {pawn entry exit goal : V}
    (fixEntry : copy entry = entry) (fixExit : copy exit = exit)
    (inbound : lower.Reachable pawn entry)
    (middle : board.Reachable entry exit)
    (outbound : lower.Reachable exit goal) :
    board.Reachable pawn (copy goal) ∧ board.Reachable (copy pawn) goal := by
  have entering : board.Reachable pawn entry := inbound.mono embed
  have leaving : board.Reachable exit goal := outbound.mono embed
  have enteringCopy : board.Reachable (copy pawn) entry := by
    simpa [fixEntry] using inbound.map copy
  have leavingCopy : board.Reachable exit (copy goal) := by
    simpa [fixExit] using outbound.map copy
  exact ⟨entering.trans (middle.trans leavingCopy),
    enteringCopy.trans (middle.trans leaving)⟩

#print axioms reflectedRoutes

end QuoridorMiddle
