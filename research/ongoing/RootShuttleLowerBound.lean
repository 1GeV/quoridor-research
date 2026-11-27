import PawnWallEnvelope

namespace Quoridor.ShuttleLowerBound

open WallEnvelope
open SimpleGraph

/-- A jump against a defender on the goal rank either finishes the game
    or returns to the initial square, which the pawn rule forbids. -/
theorem contact_move_ends_on_goal {board : Board} {runner defender target : Cell}
    (live : runner.2 ≠ 8) (back : defender.2 = 8)
    (contact : Open board runner defender) (step : Open board defender target)
    (different : target ≠ runner) : target.2 = 8 := by
  obtain ⟨sameFile, rankStep⟩ :=
    contact.1.resolve_right (fun sameRank => live (sameRank.1.trans back))
  rcases step.1 with ⟨otherFile, otherRank⟩ | ⟨targetRank, _⟩
  · exfalso
    apply different
    apply Prod.ext
    · exact otherFile.symm.trans sameFile.symm
    · apply Fin.ext
      have rankEnd : defender.2.val = 8 := by simp [back]
      have targetMax := target.2.isLt
      have startMax := runner.2.isLt
      simp only [UnitApart] at rankStep otherRank
      omega
  · exact targetRank.symm.trans back

/-- A segment holds the defender on the goal rank and uses only edge
    deletions, as on any shuttling continuation after a distance-based stop. -/
inductive Run (reference : Board) : Cell → ℕ → Prop
  | finish {p} : p.2 = 8 → Run reference p 0
  | wait {p n} : Run reference p n → Run reference p (n + 1)
  | move {board p defender target n} :
      board ⊆ reference → p.2 ≠ 8 → defender.2 = 8 →
      PawnDest board ⟨p, defender, true⟩ target →
      Run reference target n → Run reference p (n + 1)

/-- Any winning run yields an ordinary route of no greater length on the
    board at the stop. Truncate a terminal jump at its first edge. -/
theorem route_from_run {reference : Board} {p : Cell} {n : ℕ}
    (run : Run reference p n) :
    ∃ endCell, endCell.2 = 8 ∧ ∃ path : (boardGraph reference).Walk p endCell, path.length ≤ n := by
  induction run with
  | finish good => exact ⟨_, good, Walk.nil, by simp⟩
  | wait _ ih =>
    obtain ⟨goal, good, path, length⟩ := ih
    exact ⟨goal, good, path, Nat.le_trans length (Nat.le_succ _)⟩
  | move preserve _ back chosen _ ih =>
    rcases chosen with ⟨link, _⟩ | ⟨contact, _, _, _⟩
    · obtain ⟨goal, good, path, length⟩ := ih
      have openBefore : (boardGraph reference).Adj _ _ := ⟨link.1, preserve link.2⟩
      exact ⟨goal, good, Walk.cons openBefore path, by simpa using Nat.succ_le_succ length⟩
    · have openBefore : (boardGraph reference).Adj _ _ := ⟨contact.1, preserve contact.2⟩
      exact ⟨_, back, Walk.cons openBefore Walk.nil, by simp⟩

theorem safe_switch {reference : Board} {p : Cell} {remaining : ℕ}
    (long : ∀ goal, goal.2 = 8 →
      ∀ path : (boardGraph reference).Walk p goal, remaining < path.length) :
    ∀ played ≤ remaining, ¬ Run reference p played := by
  intro played within run
  obtain ⟨goal, goalRow, path, length⟩ := route_from_run run
  exact (Nat.not_lt_of_ge (Nat.le_trans length within)) (long goal goalRow path)

#print axioms contact_move_ends_on_goal
#print axioms route_from_run
#print axioms safe_switch

end Quoridor.ShuttleLowerBound
