import «03-root-certificates»

namespace Quoridor.Slices

variable {State : Type} [Fintype State]

theorem finiteWin_of_live_choices (game : Arena State) (contender : Player) (s : State)
    (live : game.terminal s = none)
    (active : ∃ t, game.step s t)
    (choice : game.turn s = contender → ∃ t, game.step s t ∧ FiniteWin game contender t)
    (replies : game.turn s ≠ contender →
      ∀ t, game.step s t → FiniteWin game contender t) :
    FiniteWin game contender s := by
  classical
  by_cases own : game.turn s = contender
  · obtain ⟨t, step, n, win⟩ := choice own
    exact ⟨n + 1, Or.inr ⟨live, by
      rw [if_pos own]
      exact ⟨t, step, win⟩⟩⟩
  · let bound (t : State) : Nat :=
      if h : FiniteWin game contender t then Nat.find h else 0
    let limit := Finset.univ.sup bound
    refine ⟨limit + 1, Or.inr ⟨live, ?_⟩⟩
    rw [if_neg own]
    refine ⟨active, ?_⟩
    intro t step
    have win := replies own t step
    apply reaches_mono game contender (Finset.le_sup (Finset.mem_univ t) : bound t ≤ limit)
    simpa only [bound, dif_pos win] using Nat.find_spec win

/-- A slice can end at an already verified continuation. Interior moves
    must reduce a local rank. No bound on the external win is asserted. -/
structure SliceWin (game : Arena State) (contender : Player) where
  domain : State → Prop
  rank : State → Nat
  active : ∀ s, domain s → game.terminal s = none → ∃ t, game.step s t
  safeTerminal : ∀ s, domain s → game.terminal s ≠ some contender → game.terminal s = none
  choose : ∀ s, domain s → game.terminal s = none → game.turn s = contender →
    ∃ t, game.step s t ∧ (FiniteWin game contender t ∨ (domain t ∧ rank t < rank s))
  cover : ∀ s t, domain s → game.terminal s = none → game.turn s ≠ contender →
    game.step s t → FiniteWin game contender t ∨ (domain t ∧ rank t < rank s)

theorem SliceWin.sound {game : Arena State} {contender : Player}
    (cert : SliceWin game contender) (s : State) (member : cert.domain s) :
    FiniteWin game contender s := by
  have helper (n : Nat) : ∀ t, cert.domain t → cert.rank t = n → FiniteWin game contender t := by
    induction n using Nat.strongRecOn with
    | ind n ih =>
      intro t inside rank
      by_cases won : game.terminal t = some contender
      · exact ⟨0, won⟩
      · have live := cert.safeTerminal t inside won
        have nextWins : ∀ u, (FiniteWin game contender u ∨
            (cert.domain u ∧ cert.rank u < cert.rank t)) → FiniteWin game contender u := by
          rintro u (verified | ⟨inDomain, smaller⟩)
          · exact verified
          · exact ih (cert.rank u) (rank ▸ smaller) u inDomain rfl
        apply finiteWin_of_live_choices game contender t live (cert.active t inside live)
        · intro own
          obtain ⟨u, step, proven⟩ := cert.choose t inside live own
          exact ⟨u, step, nextWins u proven⟩
        · intro opp u step
          exact nextWins u (cert.cover t u inside live opp step)
  exact helper _ s member rfl

/-- Safety may stay in the slice forever or enter a verified safety continuation. -/
structure SliceSafety (game : Arena State) (threat : Player) where
  domain : State → Prop
  safe : ∀ s, domain s → game.terminal s ≠ some threat
  allThreat : ∀ s t, domain s → game.terminal s = none → game.turn s = threat →
    game.step s t → domain t ∨ ¬ FiniteWin game threat t
  someReply : ∀ s, domain s → game.terminal s = none → game.turn s ≠ threat →
    ∃ t, game.step s t ∧ (domain t ∨ ¬ FiniteWin game threat t)

theorem SliceSafety.sound {game : Arena State} {threat : Player}
    (active : ∀ s, game.terminal s = none → ∃ t, game.step s t)
    (cert : SliceSafety game threat) (s : State) (member : cert.domain s) :
    ¬ FiniteWin game threat s := by
  classical
  let known := safetyComplement game threat active
  let combined : SafetyCertificate game threat := by
    refine ⟨fun t => cert.domain t ∨ known.domain t, ?_, ?_, ?_⟩
    · rintro t (inside | external)
      · exact cert.safe t inside
      · exact known.safe t external
    · intro t u which live own step
      rcases which with inside | external
      · exact cert.allThreat t u inside live own step
      · exact Or.inr (known.allThreat t u external live own step)
    · intro t which live opp
      rcases which with inside | external
      · exact cert.someReply t inside live opp
      · obtain ⟨u, step, out⟩ := known.someReply t external live opp
        exact ⟨u, step, Or.inr out⟩
  intro ⟨n, win⟩
  exact safetyCertificate_sound combined s (Or.inl member) n win

#print axioms SliceWin.sound
#print axioms SliceSafety.sound

end Quoridor.Slices
