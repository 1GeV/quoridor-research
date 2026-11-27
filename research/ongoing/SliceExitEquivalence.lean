import «03-root-certificates»

namespace Quoridor.SliceExit

variable {State : Type}

def collapsed (full : Arena State) (contender : Player) (inside exitWin : State → Prop)
    [DecidablePred inside] [DecidablePred exitWin] : Arena State where
  turn := full.turn
  terminal := fun s => if inside s then full.terminal s
    else if exitWin s then some contender else none
  step := fun s t => if inside s then full.step s t else s = t

theorem outside_not_win (full : Arena State) (contender : Player) (inside exitWin : State → Prop)
    [DecidablePred inside] [DecidablePred exitWin] {s : State} (out : ¬ inside s)
    (negative : ¬ exitWin s) (n : Nat) :
    ¬ Reaches (collapsed full contender inside exitWin) contender n s := by
  classical
  induction n with
  | zero => simp [Reaches, collapsed, out, negative]
  | succ n ih =>
    intro proof
    rcases proof with endWin | ⟨_, branches⟩
    · simp [collapsed, out, negative] at endWin
    · by_cases own : full.turn s = contender
      · simp only [collapsed, own, if_true, if_neg out] at branches
        obtain ⟨t, rfl, winning⟩ := branches
        exact ih winning
      · simp only [collapsed, own, if_false, if_neg out] at branches
        exact ih (branches.2 s rfl)

theorem outside_win (full : Arena State) (contender : Player) (inside exitWin : State → Prop)
    [DecidablePred inside] [DecidablePred exitWin] {s : State} (out : ¬ inside s)
    (positive : exitWin s) (n : Nat) :
    Reaches (collapsed full contender inside exitWin) contender n s := by
  cases n <;> simp [Reaches, collapsed, out, positive]

theorem full_to_collapsed (full : Arena State) (contender : Player) (inside exitWin : State → Prop)
    [DecidablePred inside] [DecidablePred exitWin]
    (complete : ∀ s, ¬ inside s → FiniteWin full contender s → exitWin s)
    {n : Nat} {s : State} (proof : Reaches full contender n s) :
    Reaches (collapsed full contender inside exitWin) contender n s := by
  classical
  induction n generalizing s with
  | zero =>
    by_cases insideNow : inside s
    · simpa [Reaches, collapsed, insideNow] using proof
    · exact outside_win full contender inside exitWin insideNow (complete s insideNow ⟨0, proof⟩) 0
  | succ n ih =>
    by_cases insideNow : inside s
    · rcases proof with endWin | ⟨live, branches⟩
      · exact Or.inl (by simpa [collapsed, insideNow] using endWin)
      · refine Or.inr ⟨by simpa [collapsed, insideNow] using live, ?_⟩
        by_cases own : full.turn s = contender
        · simp only [own, if_true] at branches
          obtain ⟨t, move, win⟩ := branches
          simp only [collapsed, own, insideNow, if_true]
          exact ⟨t, move, ih win⟩
        · simp only [own, if_false] at branches
          simp only [collapsed, own, insideNow, if_true, if_false]
          exact ⟨branches.1, fun t move => ih (branches.2 t move)⟩
    · exact outside_win full contender inside exitWin insideNow
        (complete s insideNow ⟨n + 1, proof⟩) (n + 1)

theorem collapsed_to_full (full : Arena State) (contender : Player) (inside exitWin : State → Prop)
    [DecidablePred inside] [DecidablePred exitWin] {exitBound : Nat}
    (sound : ∀ s, ¬ inside s → exitWin s → Reaches full contender exitBound s)
    {n : Nat} {s : State}
    (proof : Reaches (collapsed full contender inside exitWin) contender n s) :
    Reaches full contender (exitBound + n) s := by
  classical
  induction n generalizing s with
  | zero =>
    by_cases insideNow : inside s
    · have endWin : Reaches full contender 0 s := by simpa [Reaches, collapsed, insideNow] using proof
      exact reaches_mono full contender (Nat.zero_le _) s endWin
    · have positive : exitWin s := by
        by_contra negative
        exact outside_not_win full contender inside exitWin insideNow negative 0 proof
      simpa using sound s insideNow positive
  | succ n ih =>
    by_cases insideNow : inside s
    · rcases proof with endWin | ⟨live, branches⟩
      · exact Or.inl (by simpa [collapsed, insideNow] using endWin)
      · refine Or.inr ⟨by simpa [collapsed, insideNow] using live, ?_⟩
        by_cases own : full.turn s = contender
        · simp only [own, if_true]
          simp only [collapsed, own, insideNow, if_true] at branches
          obtain ⟨t, move, win⟩ := branches
          exact ⟨t, move, ih win⟩
        · simp only [own, if_false]
          simp only [collapsed, own, insideNow, if_true, if_false] at branches
          exact ⟨branches.1, fun t move => ih (branches.2 t move)⟩
    · have positive : exitWin s := by
        by_contra negative
        exact outside_not_win full contender inside exitWin insideNow negative (n + 1) proof
      exact reaches_mono full contender (Nat.le_add_right _ _) s (sound s insideNow positive)

/-- Treat certified exit wins as terminal, and all remaining exits as stalls.
    The resulting local attractor is exact when the exit labels are exact. -/
theorem finite_win_iff (full : Arena State) (contender : Player) (inside exitWin : State → Prop)
    [DecidablePred inside] [DecidablePred exitWin] {exitBound : Nat}
    (sound : ∀ s, ¬ inside s → exitWin s → Reaches full contender exitBound s)
    (complete : ∀ s, ¬ inside s → FiniteWin full contender s → exitWin s) (s : State) :
    FiniteWin (collapsed full contender inside exitWin) contender s ↔ FiniteWin full contender s := by
  constructor
  · rintro ⟨n, win⟩
    exact ⟨exitBound + n, collapsed_to_full full contender inside exitWin sound win⟩
  · rintro ⟨n, win⟩
    exact ⟨n, full_to_collapsed full contender inside exitWin complete win⟩

end Quoridor.SliceExit

#print axioms Quoridor.SliceExit.finite_win_iff
