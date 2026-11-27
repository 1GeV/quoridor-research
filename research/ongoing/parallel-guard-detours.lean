import Mathlib.Combinatorics.SimpleGraph.Connectivity.Connected

namespace QuoridorGuard

variable {Cell : Type}
variable {before after : SimpleGraph Cell}

theorem reachableIffOfDetours
    (onlyDeletes : after ≤ before)
    (detour : ∀ {a b}, before.Adj a b → ¬ after.Adj a b → after.Reachable a b)
    (start goal : Cell) :
    before.Reachable start goal ↔ after.Reachable start goal := by
  classical
  constructor
  · rintro ⟨path⟩
    induction path with
    | nil => exact .rfl
    | @cons u v w edge _ ih =>
      by_cases remains : after.Adj u v
      · exact remains.reachable.trans ih
      · exact (detour edge remains).trans ih
  · intro path
    exact path.mono onlyDeletes

/-- Connect the endpoints of both edges deleted by a two-square wall using
    two parallel rails and a surviving bridge. The lemma applies to either
    orientation after relabeling the six cells. -/
theorem reachableIffOfTwoEdgeWall
    {leftBridge rightBridge leftNear rightNear leftFar rightFar : Cell}
    (onlyDeletes : after ≤ before)
    (bridge : after.Adj leftBridge rightBridge)
    (leftInner : after.Adj leftNear leftBridge)
    (rightInner : after.Adj rightBridge rightNear)
    (leftOuter : after.Adj leftFar leftNear)
    (rightOuter : after.Adj rightNear rightFar)
    (cutsOnly : ∀ {a b}, before.Adj a b → ¬ after.Adj a b →
      (a = leftNear ∧ b = rightNear) ∨ (a = rightNear ∧ b = leftNear) ∨
      (a = leftFar ∧ b = rightFar) ∨ (a = rightFar ∧ b = leftFar))
    (start goal : Cell) :
    before.Reachable start goal ↔ after.Reachable start goal := by
  have near := leftInner.reachable.trans (bridge.reachable.trans rightInner.reachable)
  have far := leftOuter.reachable.trans (near.trans rightOuter.reachable)
  apply reachableIffOfDetours onlyDeletes _ start goal
  intro a b edge removed
  rcases cutsOnly edge removed with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩ |
    ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
  · exact near
  · exact near.symm
  · exact far
  · exact far.symm

#print axioms reachableIffOfDetours
#print axioms reachableIffOfTwoEdgeWall

end QuoridorGuard
