import Mathlib.Algebra.BigOperators.Group.Finset.Basic
import Mathlib.Data.Finset.Card
import Mathlib.Data.Int.Basic

namespace Quoridor.OpeningCrossings

/-- The file displacement between any two turns is bounded by the
    number of lateral actions during that interval. -/
theorem displacement_le_lateral
    (file : ℕ → ℤ) (lateral : ℕ → ℕ) (mono : Monotone lateral)
    (step : ∀ i, (file (i + 1) - file i).natAbs ≤ lateral (i + 1) - lateral i)
    (start len : ℕ) :
    (file (start + len) - file start).natAbs + lateral start ≤ lateral (start + len) := by
  induction len with
  | zero => simp
  | succ len ih =>
    change (file (start + len + 1) - file start).natAbs + lateral start ≤
      lateral (start + len + 1)
    have step' := step (start + len)
    have left : lateral (start + len) ≤ lateral (start + len + 1) :=
      mono (Nat.le_succ (start + len))
    have combined := Int.natAbs_add_le
      (file (start + len + 1) - file (start + len))
      (file (start + len) - file start)
    have rewrite :
        file (start + len + 1) - file (start + len) + (file (start + len) - file start)
        = file (start + len + 1) - file start := by omega
    rw [rewrite] at combined
    omega

/-- Sampling the trajectory at first upward crossings can forget turns,
    but cannot create more total file movement than was available. -/
theorem sampled_crossing_variation
    (file : ℕ → ℤ) (lateral : ℕ → ℕ) (mono : Monotone lateral)
    (step : ∀ i, (file (i + 1) - file i).natAbs ≤ lateral (i + 1) - lateral i)
    (time : ℕ → ℕ) (ordered : Monotone time) (n : ℕ) :
    (∑ i ∈ Finset.range n, (file (time (i + 1)) - file (time i)).natAbs)
      + lateral (time 0) ≤ lateral (time n) := by
  induction n with
  | zero => simp
  | succ n ih =>
    have le : time n ≤ time (n + 1) := ordered (Nat.le_succ n)
    have h := displacement_le_lateral file lateral mono step (time n) (time (n + 1) - time n)
    rw [Nat.add_sub_of_le le] at h
    rw [Finset.sum_range_succ]
    omega

/-- Once a certified first-arrival stop closes the crossing edge, a
    later excursion cannot make the same rung available. -/
theorem no_revisit_reopens_rung {Rung : Type}
    (deleted : ℕ → Set Rung) (permanent : Monotone deleted)
    {arrival crossing : ℕ} (ordered : arrival ≤ crossing)
    {rung : Rung} (stop : rung ∈ deleted arrival) :
    rung ∈ deleted crossing :=
  permanent ordered stop

/-- Candidate generation may use only minimal obstructions, then fill
    unused slots. Every finite obstruction contains a minimal one. -/
theorem has_minimal_obstruction {Wall : Type}
    (stops : Finset Wall → Prop) (installed : Finset Wall)
    (blocked : ¬ stops installed) :
    ∃ minimal ⊆ installed, ¬ stops minimal ∧ ∀ smaller ⊂ minimal, stops smaller := by
  classical
  by_cases minimal : ∀ smaller ⊂ installed, stops smaller
  · exact ⟨installed, Finset.Subset.refl _, blocked, minimal⟩
  · push Not at minimal
    obtain ⟨smaller, strict, fails⟩ := minimal
    obtain ⟨witness, within, obstruction, least⟩ :=
      has_minimal_obstruction stops smaller fails
    exact ⟨witness, within.trans strict.le, obstruction, least⟩
termination_by installed.card
decreasing_by exact Finset.card_lt_card strict

#print axioms displacement_le_lateral
#print axioms sampled_crossing_variation
#print axioms no_revisit_reopens_rung
#print axioms has_minimal_obstruction

end Quoridor.OpeningCrossings
