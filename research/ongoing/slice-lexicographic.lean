import Lean

namespace Quoridor.SliceRank

/-- Pawn moves lower their slice rank. Wall placements spend stock and
    may enter a slice with a larger pawn rank. -/
inductive Decreases : Nat × Nat → Nat × Nat → Prop
  | pawn {stock before after : Nat} (lower : after < before) :
      Decreases (stock, after) (stock, before)
  | wall {fewer stock before after : Nat} (spent : fewer < stock) :
      Decreases (fewer, after) (stock, before)

theorem bounded {limit : Nat} {next here : Nat × Nat}
    (step : Decreases next here) (nextRank : next.2 < limit) :
    next.1 * limit + next.2 < here.1 * limit + here.2 := by
  cases step with
  | pawn lower => exact Nat.add_lt_add_left lower _
  | @wall fewer stock before after spent =>
    simp only at nextRank ⊢
    calc
      fewer * limit + after < fewer * limit + limit :=
        Nat.add_lt_add_left nextRank _
      _ = (fewer + 1) * limit := by simp [Nat.add_mul]
      _ ≤ stock * limit := Nat.mul_le_mul_right _ (Nat.succ_le_of_lt spent)
      _ ≤ stock * limit + before := Nat.le_add_right _ _

/-- A lexicographically checked transition yields a decreasing natural
    number even when the proof stores only the separate slice ranks. -/
theorem bounded_on_states {State : Type} (rank : State → Nat × Nat) (limit : Nat)
    (rankBound : ∀ s, (rank s).2 < limit) {here next : State}
    (step : Decreases (rank next) (rank here)) :
    (rank next).1 * limit + (rank next).2 < (rank here).1 * limit + (rank here).2 :=
  bounded step (rankBound next)

end Quoridor.SliceRank

#print axioms Quoridor.SliceRank.bounded_on_states
