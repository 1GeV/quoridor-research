import Mathlib.Data.Fin.Basic
import Lean.Elab.Tactic.Omega

namespace QuoridorRace

/-- An ordinary A step along one static edge leaves B at least tied in distance. -/
theorem marginAfterOpponentStep {b a aNext : Nat}
    (margin : b < a) (edge : a ≤ aNext + 1) : b ≤ aNext := by
  omega

/-- An A jump must land next to B. Checking that landing statically preserves the margin. -/
theorem marginAfterOpponentJump {b : Nat} {Cell : Type}
    (neighbor : Cell → Prop) (aDist : Cell → Nat)
    (guard : ∀ cell, neighbor cell → b < aDist cell)
    (landing : Cell) (landingNeighbor : neighbor landing) : b < aDist landing :=
  guard landing landingNeighbor

/-- Choosing the unoccupied, distance-decreasing neighbor restores a strict margin. -/
theorem marginAfterFreeAdvance {b bNext aNext : Nat}
    (descent : bNext + 1 = b) (prior : b ≤ aNext) : bNext < aNext := by
  omega

/-- When the decreasing neighbor is occupied, the distance guard at that cell
    also covers any legal B jump past it. -/
theorem marginAfterCounterJump {b approach landing aNext : Nat}
    (descent : approach + 1 = b) (oneEdge : landing ≤ approach + 1)
    (guard : b < aNext) : landing ≤ b ∧ landing < aNext := by
  omega

structure Square where
  file : Int
  row : Int
  deriving DecidableEq

def Adjacent (a b : Square) : Prop :=
  (a.row = b.row ∧ (a.file + 1 = b.file ∨ b.file + 1 = a.file)) ∨
  (a.file = b.file ∧ (a.row + 1 = b.row ∨ b.row + 1 = a.row))

inductive Direction
  | left
  | right

def Through (direction : Direction) (start middle finish : Int) : Prop :=
  match direction with
  | .left => middle + 1 = start ∧ finish + 1 = middle
  | .right => start + 1 = middle ∧ middle + 1 = finish

/-- A jump maintaining its starting row must be a straight horizontal jump. -/
theorem sameRowJump (start middle finish : Square)
    (first : Adjacent start middle) (second : Adjacent middle finish)
    (sameRow : start.row = finish.row) (noReturn : finish ≠ start) :
    middle.row = start.row ∧
      ∃ direction, Through direction start.file middle.file finish.file := by
  rcases first with ⟨r₁, f₁ | f₁⟩ | ⟨f₁, r₁ | r₁⟩ <;>
    rcases second with ⟨r₂, f₂ | f₂⟩ | ⟨f₂, r₂ | r₂⟩
  all_goals
    first
    | exact ⟨by omega, .left, by simp [Through]; omega⟩
    | exact ⟨by omega, .right, by simp [Through]; omega⟩
    | exfalso
      first
      | omega
      | apply noReturn
        have hf : finish.file = start.file := by omega
        have hr : finish.row = start.row := by omega
        cases start
        cases finish
        cases hf
        cases hr
        rfl

/-- Between consecutive horizontal jumps in the same row, A changes cells.
    Hence A cannot be the intervening pawn for a jump in the reverse direction. -/
theorem sameDirection {first second : Direction} {start middle next newMiddle finish : Int}
    (one : Through first start middle next)
    (two : Through second next newMiddle finish)
    (opponentMoves : middle ≠ newMiddle) : first = second := by
  cases first <;> cases second <;> simp [Through] at one two
  all_goals first | rfl | omega

def Straight (direction : Direction) (a b : Fin 9) : Prop :=
  match direction with
  | .left => b.val + 2 = a.val
  | .right => a.val + 2 = b.val

theorem fiveStraightImpossible (direction : Direction) (file : Nat → Fin 9) (t : Nat)
    (jumps : ∀ k, k < 5 → Straight direction (file (t + k)) (file (t + (k + 1)))) :
    False := by
  have j₀ := jumps 0 (by decide)
  have j₁ := jumps 1 (by decide)
  have j₂ := jumps 2 (by decide)
  have j₃ := jumps 3 (by decide)
  have j₄ := jumps 4 (by decide)
  have startBound := (file t).isLt
  have endBound := (file (t + 5)).isLt
  cases direction <;> simp [Straight] at j₀ j₁ j₂ j₃ j₄ <;> omega

/-- An active trajectory whose potential is monotone and cannot stay unchanged for
    five rounds has at most five times its initial potential in ordinary rounds. -/
theorem ordinaryRoundBound (potential : Nat → Nat) (n : Nat)
    (positive : ∀ t, t ≤ n → 0 < potential t)
    (monotone : ∀ t, t < n → potential (t + 1) ≤ potential t)
    (plateau : ∀ t, t + 5 ≤ n →
      ¬ ∀ k, k < 5 → potential (t + k + 1) = potential (t + k)) :
    n < 5 * potential 0 := by
  have decrease (t : Nat) (inside : t + 5 ≤ n) : potential (t + 5) < potential t := by
    have h₀ : potential (t + 1) ≤ potential t := monotone t (by omega)
    have h₁ : potential (t + 2) ≤ potential (t + 1) := monotone (t + 1) (by omega)
    have h₂ : potential (t + 3) ≤ potential (t + 2) := monotone (t + 2) (by omega)
    have h₃ : potential (t + 4) ≤ potential (t + 3) := monotone (t + 3) (by omega)
    have h₄ : potential (t + 5) ≤ potential (t + 4) := monotone (t + 4) (by omega)
    have step (k : Nat) (small : k < 5) (same : potential (t + 5) = potential t) :
        potential (t + k + 1) = potential (t + k) := by
      have cases : k = 0 ∨ k = 1 ∨ k = 2 ∨ k = 3 ∨ k = 4 := by omega
      rcases cases with rfl | rfl | rfl | rfl | rfl
      · change potential (t + 1) = potential t
        omega
      · change potential (t + 2) = potential (t + 1)
        omega
      · change potential (t + 3) = potential (t + 2)
        omega
      · change potential (t + 4) = potential (t + 3)
        omega
      · change potential (t + 5) = potential (t + 4)
        omega
    by_contra! noDecrease
    apply plateau t inside
    exact fun k small => step k small (by omega)
  have telescoped (m : Nat) : 5 * m ≤ n → potential (5 * m) + m ≤ potential 0 := by
    induction m with
    | zero => simp
    | succ m ih =>
      intro inside
      have prev := ih (by omega)
      have drop := decrease (5 * m) (by omega)
      rw [Nat.mul_succ]
      omega
  by_contra! tooLong
  have allRounds := telescoped (potential 0) tooLong
  have nonzero := positive (5 * potential 0) tooLong
  omega

/-- A chain of unchanged potentials yields consecutive jumps in one direction.
    The active trajectory therefore ends within the stated ordinary-round bound. -/
theorem boundFromHorizontalJumps (potential : Nat → Nat) (file : Nat → Fin 9)
    (direction : Nat → Direction) (n : Nat)
    (positive : ∀ t, t ≤ n → 0 < potential t)
    (monotone : ∀ t, t < n → potential (t + 1) ≤ potential t)
    (flatJump : ∀ t, t < n → potential (t + 1) = potential t →
      Straight (direction t) (file t) (file (t + 1)))
    (flatNext : ∀ t, t + 1 < n →
      potential (t + 1) = potential t → potential (t + 2) = potential (t + 1) →
      direction (t + 1) = direction t) :
    n < 5 * potential 0 := by
  apply ordinaryRoundBound potential n positive monotone
  intro t inside equal
  have dirEq (k : Nat) (small : k < 5) : direction (t + k) = direction t := by
    induction k with
    | zero => rfl
    | succ k ih =>
      have p₀ := equal k (by omega)
      have p₁ := equal (k + 1) (by omega)
      have same := flatNext (t + k) (by omega) p₀ (by
        simpa only [Nat.add_assoc] using p₁)
      exact same.trans (ih (by omega))
  apply fiveStraightImpossible (direction t) file t
  intro k small
  have jump := flatJump (t + k) (by omega) (equal k small)
  rw [dirEq k small] at jump
  simpa only [Nat.add_assoc] using jump

#print axioms sameRowJump
#print axioms sameDirection
#print axioms boundFromHorizontalJumps
end QuoridorRace
