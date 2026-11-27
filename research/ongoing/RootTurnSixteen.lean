import Mathlib.Data.Nat.Basic

namespace Quoridor.TurnSixteen

/-- A terminal jump is counted as its first vertical edge. Every other
pawn action is an ordinary step under the guarded back-row policy.
The file of the final rung differs from the starting file. -/
theorem classify
    (turns walls up down left right : Nat)
    (accounting : turns = walls + up + down + left + right)
    (rankProgress : up = down + 8)
    (offFile : left ≠ right)
    (horizon : turns ≤ 16)
    (highStock : 6 ≤ walls) :
    walls ≤ 7 ∧ down = 0 ∧
      ((left + right = 1 ∧ turns = walls + 9) ∨
       (walls = 6 ∧ turns = 16 ∧
        ((left = 2 ∧ right = 0) ∨ (left = 0 ∧ right = 2)))) := by
  omega

/-- Once the turn-15 search has excluded early wins for the same policy,
six walls leave exactly two lateral actions in the same direction. -/
theorem six_at_sixteen
    (up down left right : Nat)
    (accounting : 16 = 6 + up + down + left + right)
    (rankProgress : up = down + 8)
    (offFile : left ≠ right) :
    down = 0 ∧ ((left = 2 ∧ right = 0) ∨ (left = 0 ∧ right = 2)) := by
  omega

/-- With five placements, either one retreat accompanies the sole lateral
action, or all three surplus pawn actions are lateral. -/
theorem five_at_sixteen
    (up down left right : Nat)
    (accounting : 16 = 5 + up + down + left + right)
    (rankProgress : up = down + 8) :
    (down = 1 ∧ left + right = 1) ∨ (down = 0 ∧ left + right = 3) := by
  omega

#print axioms classify
#print axioms six_at_sixteen
#print axioms five_at_sixteen

end Quoridor.TurnSixteen

namespace Quoridor.TurnSeventeen

/-- Eight or more wall placements leave just one possible move count for
an attack that reaches the last row outside its starting file. -/
theorem high_stock
    (turns walls up down left right : Nat)
    (accounting : turns = walls + up + down + left + right)
    (rankProgress : up = down + 8) (offFile : left ≠ right)
    (horizon : turns ≤ 17) (highStock : 8 ≤ walls) :
    walls = 8 ∧ turns = 17 ∧ down = 0 ∧ left + right = 1 := by
  omega

/-- At seven placements the only off-file targets by turn 17 come from
one lateral step by turn 16 or two in the same direction on turn 17. -/
theorem seven_stock
    (turns up down left right : Nat)
    (accounting : turns = 7 + up + down + left + right)
    (rankProgress : up = down + 8) (offFile : left ≠ right)
    (horizon : turns ≤ 17) :
    down = 0 ∧ ((turns = 16 ∧ left + right = 1) ∨
      (turns = 17 ∧ ((left = 2 ∧ right = 0) ∨ (left = 0 ∧ right = 2)))) := by
  omega

/-- At six placements there are only two new action counts on turn 17. -/
theorem six_at_seventeen
    (up down left right : Nat)
    (accounting : 17 = 6 + up + down + left + right)
    (rankProgress : up = down + 8) :
    (down = 1 ∧ left + right = 1) ∨ (down = 0 ∧ left + right = 3) := by
  omega

#print axioms seven_stock
#print axioms six_at_seventeen

#print axioms high_stock

end Quoridor.TurnSeventeen
