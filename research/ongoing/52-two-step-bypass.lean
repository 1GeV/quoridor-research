import Mathlib.Data.Fin.Basic
import Lean.Elab.Tactic.Omega

namespace QuoridorTwoStepBypass

def ReadyForOpponent (remaining distance gap : Nat) : Prop :=
  remaining < distance ∧ 2 ≤ gap

/-- A turn spent climbing restores the strict distance margin and prevents contact. -/
theorem afterAdvance {remaining nextRemaining distance gap : Nat}
    (climb : nextRemaining + 1 = remaining)
    (distanceMargin : remaining ≤ distance)
    (above : 1 ≤ gap) :
    ReadyForOpponent nextRemaining distance (gap + 1) := by
  unfold ReadyForOpponent
  omega

/-- A wall followed by a lateral reply preserves the margin. -/
theorem afterCompensatedSidestep {remaining distance nextDistance gap : Nat}
    (ready : ReadyForOpponent remaining distance gap)
    (wallDistance : distance ≤ nextDistance) :
    ReadyForOpponent remaining nextDistance gap := by
  unfold ReadyForOpponent at *
  omega

/-- The first reply during a two-step sidestep either preserves the margin
or lands exactly on the ordinary race tie. -/
theorem twoStepFirstReply {remaining distance nextDistance gap nextGap : Nat}
    (strict : remaining < distance) (above : 3 ≤ gap)
    (oneEdge : distance ≤ nextDistance + 1) (rowChange : gap ≤ nextGap + 1) :
    ReadyForOpponent remaining nextDistance nextGap ∨
      (nextDistance = remaining ∧ 2 ≤ nextGap) := by
  unfold ReadyForOpponent
  omega

/-- An extra turn of distance margin covers both lateral actions. -/
theorem twoStepWithoutRepair {remaining distance nextDistance gap nextGap : Nat}
    (spare : remaining + 2 ≤ distance) (above : 3 ≤ gap)
    (oneEdge : distance ≤ nextDistance + 1) (rowChange : gap ≤ nextGap + 1) :
    ReadyForOpponent remaining nextDistance nextGap := by
  unfold ReadyForOpponent
  omega

/-- A legal repair wall that restores the extra turn re-enters the same margin. -/
theorem twoStepAfterRepair {remaining repairedDistance nextDistance gap nextGap : Nat}
    (repair : remaining + 2 ≤ repairedDistance) (above : 3 ≤ gap)
    (oneEdge : repairedDistance ≤ nextDistance + 1)
    (rowChange : gap ≤ nextGap + 1) :
    ReadyForOpponent remaining nextDistance nextGap :=
  twoStepWithoutRepair repair above oneEdge rowChange

end QuoridorTwoStepBypass

