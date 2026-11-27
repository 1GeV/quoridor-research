import Lean

namespace Quoridor.RankTransfer

structure Game (State : Type) where
  wins : State → Prop
  live : State → Prop
  attackerTurn : State → Prop
  step : State → State → Prop

variable {State : Type}

def Reaches (game : Game State) : Nat → State → Prop
  | 0, s => game.wins s
  | n + 1, s => game.wins s ∨
      (game.live s ∧
        ((game.attackerTurn s ∧ ∃ t, game.step s t ∧ Reaches game n t) ∨
          (¬ game.attackerTurn s ∧ (∃ t, game.step s t) ∧
            ∀ t, game.step s t → Reaches game n t)))

theorem reaches_succ (game : Game State) {n : Nat} {s : State} :
    Reaches game n s → Reaches game (n + 1) s := by
  induction n generalizing s with
  | zero =>
    intro wh
    exact Or.inl wh
  | succ n ih =>
    rintro (win | ⟨live, wa | wd⟩)
    · exact Or.inl win
    · obtain ⟨turn, t, step, child⟩ := wa
      exact Or.inr ⟨live, Or.inl ⟨turn, t, step, ih child⟩⟩
    · obtain ⟨turn, stepExists, children⟩ := wd
      exact Or.inr ⟨live, Or.inr ⟨turn, stepExists, fun t step => ih (children t step)⟩⟩

theorem reaches_mono (game : Game State) {m n : Nat} {s : State} (h : m ≤ n) :
    Reaches game m s → Reaches game n s := by
  induction h with
  | refl => exact id
  | step _ ih => exact fun win => reaches_succ game (ih win)

def Justifies (game : Game State) (known : State → Prop) (s : State) : Prop :=
  game.live s ∧
    ((game.attackerTurn s ∧ ∃ t, game.step s t ∧ known t) ∨
      (¬ game.attackerTurn s ∧ (∃ t, game.step s t) ∧
        ∀ t, game.step s t → known t))

theorem justified_step (game : Game State) {known : State → Prop} {s : State} {n : Nat}
    (bound : ∀ t, known t → Reaches game n t) (certificate : Justifies game known s) :
    Reaches game (n + 1) s := by
  obtain ⟨live, wa | wd⟩ := certificate
  · obtain ⟨turn, t, step, win⟩ := wa
    exact Or.inr ⟨live, Or.inl ⟨turn, t, step, bound t win⟩⟩
  · obtain ⟨turn, stepExists, children⟩ := wd
    exact Or.inr ⟨live, Or.inr ⟨turn, stepExists, fun t step => bound t (children t step)⟩⟩

/-- A finite rank from an earlier board may be reused as an ordering.
    In the new board every retained state requires a fresh local check. -/
theorem transferred_rank (game : Game State) (rank : State → Nat) (kept : State → Prop)
    (check : ∀ s, kept s → game.wins s ∨
      (0 < rank s ∧ Justifies game (fun t => game.wins t ∨ kept t ∧ rank t < rank s) s))
    (s : State) (hs : kept s) : Reaches game (rank s) s := by
  generalize hr : rank s = n
  induction n using Nat.strongRecOn generalizing s with
  | ind n ih =>
    rcases check s hs with win | ⟨positive, justified⟩
    · exact reaches_mono game (Nat.zero_le n) win
    · cases n with
      | zero =>
        exact False.elim (Nat.not_lt_zero _ (hr ▸ positive))
      | succ n =>
        apply justified_step game (n := n) (certificate := justified)
        rintro t (win | ⟨ht, small⟩)
        · exact reaches_mono game (Nat.zero_le n) win
        · have lt : rank t < n + 1 := hr ▸ small
          exact reaches_mono game (Nat.le_of_lt_succ lt) (ih (rank t) lt t ht rfl)

/-- Recompute a few steps outside the retained set and then join a checked suffix. -/
def Repair (game : Game State) (known : State → Prop) : Nat → State → Prop
  | 0, s => known s
  | n + 1, s => known s ∨ Justifies game (Repair game known n) s

theorem repaired_bound (game : Game State) {known : State → Prop} {base : Nat}
    (bound : ∀ s, known s → Reaches game base s) (extra : Nat) {s : State} :
    Repair game known extra s → Reaches game (base + extra) s := by
  induction extra generalizing s with
  | zero => exact bound s
  | succ n ih =>
    rintro (already | extraStep)
    · exact reaches_mono game (Nat.le_add_right base (n + 1)) (bound s already)
    · exact justified_step game (fun _ win => ih win) extraStep

end Quoridor.RankTransfer

#print axioms Quoridor.RankTransfer.transferred_rank
#print axioms Quoridor.RankTransfer.repaired_bound
