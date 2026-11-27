import Lean

namespace Quoridor.NoFirstContact

inductive Reply {Cell : Type} (ordinary : Cell → Cell → Prop) (runner : Cell) :
    Cell → Cell → Prop
  | wall (defender : Cell) : Reply ordinary runner defender defender
  | walk {defender destination : Cell} (openEdge : ordinary defender destination) :
      Reply ordinary runner defender destination
  | jump {defender destination : Cell} (contact : ordinary defender runner) :
      Reply ordinary runner defender destination

variable {Cell : Type}

/-- A sparse-board neighborhood can be bounded by a potential on the
    original graph. A jump would need an edge to the runner first. -/
theorem reply_cannot_jump_far
    {current : Cell → Cell → Prop} {distance : Cell → Nat}
    (one_step : ∀ {x y}, current x y → distance y ≤ distance x + 1)
    {runner defender next : Cell} {elapsed : Nat}
    (prior : distance defender ≤ elapsed)
    (separate : elapsed + 1 < distance runner)
    (reply : Reply current runner defender next) :
    distance next ≤ elapsed + 1 := by
  cases reply with
  | wall => exact Nat.le_trans prior (Nat.le_succ elapsed)
  | walk edge => exact Nat.le_trans (one_step edge) (Nat.succ_le_succ prior)
  | jump edge =>
    have near : distance runner ≤ elapsed + 1 :=
      Nat.le_trans (one_step edge) (Nat.succ_le_succ prior)
    exact False.elim (Nat.not_lt_of_ge near separate)

theorem path_avoids_capture
    (distance : Cell → Nat) (runner defender : Nat → Cell)
    (ordinaryAt : Nat → Cell → Cell → Prop)
    (distance_zero : distance (defender 0) = 0)
    (one_step : ∀ t {x y}, ordinaryAt t x y → distance y ≤ distance x + 1)
    (moves : ∀ t, Reply (ordinaryAt t) (runner t) (defender t) (defender (t + 1)))
    {turns : Nat}
    (gap : ∀ t < turns, t + 1 < distance (runner t)) :
    ∀ t ≤ turns, distance (defender t) ≤ t := by
  intro t enough
  induction t with
  | zero => exact Nat.le_of_eq distance_zero
  | succ t ih =>
    exact reply_cannot_jump_far (distance := distance) (runner := runner t)
      (defender := defender t) (next := defender (t + 1))
      (one_step t) (ih (Nat.le_trans (Nat.le_succ t) enough))
      (gap t (Nat.lt_of_succ_le enough)) (moves t)

theorem reachable_before_goal
    {Cell : Type} (goal : Cell → Prop) (distance : Cell → Nat)
    (goal_clock : ∀ u, goal u → n < distance u)
    {point : Cell} (bound : distance point ≤ n) :
    ¬ goal point := fun terminal => Nat.not_lt_of_ge bound (goal_clock point terminal)

end Quoridor.NoFirstContact

#print axioms Quoridor.NoFirstContact.path_avoids_capture
#print axioms Quoridor.NoFirstContact.reachable_before_goal
