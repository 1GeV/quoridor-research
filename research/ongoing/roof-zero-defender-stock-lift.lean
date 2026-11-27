import Lean

namespace Quoridor.ZeroDefenderStock

inductive Player where
  | A
  | B
  deriving DecidableEq

structure Arena (State : Type) where
  turn : State → Player
  terminal : State → Option Player
  step : State → State → Prop

variable {State : Type}

def Reaches (game : Arena State) (winner : Player) : Nat → State → Prop
  | 0, s => game.terminal s = some winner
  | n + 1, s =>
    game.terminal s = some winner ∨
    (game.terminal s = none ∧
      if game.turn s = winner then
        ∃ t, game.step s t ∧ Reaches game winner n t
      else
        (∃ t, game.step s t) ∧
        ∀ t, game.step s t → Reaches game winner n t)

/-- A lower game is valid only on an invariant region.  The contender may
restrict their own actions; every full opponent action in the region must be
represented below; all full transitions must preserve the region. -/
structure LowerGameOn (full lower : Arena State) (contender : Player)
    (invariant : State → Prop) where
  terminalSame : ∀ s, invariant s → lower.terminal s = full.terminal s
  turnSame : ∀ s, invariant s → lower.turn s = full.turn s
  contenderMoves : ∀ s t, invariant s → full.turn s = contender →
    lower.step s t → full.step s t
  opponentMoves : ∀ s t, invariant s → full.turn s ≠ contender →
    full.step s t → lower.step s t
  fullInvariant : ∀ s t, invariant s → full.step s t → invariant t
  fullLive : ∀ s, invariant s → full.terminal s = none → ∃ t, full.step s t

theorem lowerGame_sound_on {full lower : Arena State} {contender : Player}
    {invariant : State → Prop} (comparison : LowerGameOn full lower contender invariant)
    {n : Nat} {s : State} (inside : invariant s) :
    Reaches lower contender n s → Reaches full contender n s := by
  induction n generalizing s with
  | zero =>
      intro h
      change lower.terminal s = some contender at h
      change full.terminal s = some contender
      rw [← comparison.terminalSame s inside]
      exact h
  | succ n ih =>
      intro h
      rcases h with done | ⟨lowerLive, rest⟩
      · exact Or.inl (by rw [← comparison.terminalSame s inside]; exact done)
      · have fullLive : full.terminal s = none := by
          rw [← comparison.terminalSame s inside]
          exact lowerLive
        refine Or.inr ⟨fullLive, ?_⟩
        have sameTurn : lower.turn s = contender ↔ full.turn s = contender := by
          rw [comparison.turnSame s inside]
        by_cases owns : full.turn s = contender
        · have lowerOwns : lower.turn s = contender := sameTurn.mpr owns
          simp only [lowerOwns] at rest
          rw [if_pos owns]
          obtain ⟨t, step, win⟩ := rest
          exact ⟨t, comparison.contenderMoves s t inside owns step,
            ih (comparison.fullInvariant s t inside (comparison.contenderMoves s t inside owns step)) win⟩
        · have lowerOwns : lower.turn s ≠ contender := fun hturn => owns (sameTurn.mp hturn)
          simp only [lowerOwns] at rest
          rw [if_neg owns]
          refine ⟨comparison.fullLive s inside fullLive, ?_⟩
          intro t step
          have lowerStep := comparison.opponentMoves s t inside owns step
          exact ih (comparison.fullInvariant s t inside step) (rest.2 t lowerStep)

#print axioms lowerGame_sound_on

end Quoridor.ZeroDefenderStock

