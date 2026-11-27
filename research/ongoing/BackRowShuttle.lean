import PawnWallEnvelope
import Mathlib.Data.Fintype.Card
import Mathlib.Combinatorics.SimpleGraph.Metric

namespace Quoridor.BackRow

open WallEnvelope

theorem no_straight_past_goal_row {board : Board} {runner defender : Cell}
    (runnerLive : runner.2 ≠ 8) (defenderRow : defender.2 = 8)
    (contact : Open board runner defender) :
    ¬ ∃ target, Open board defender target ∧ Straight runner defender target := by
  rintro ⟨target, step, different, aligned⟩
  obtain ⟨sameFile, apart⟩ := contact.1.resolve_right (fun same => runnerLive (same.1.trans defenderRow))
  have runnerRank : runner.2.val = 7 := by
    change runner.2.val + 1 = defender.2.val ∨ defender.2.val + 1 = runner.2.val at apart
    have defenderRank : defender.2.val = 8 := by simp [defenderRow]
    omega
  rcases aligned with vertical | horizontal
  · obtain ⟨_, targetRank⟩ := step.1.resolve_right (fun stepHoriz => by
      rcases stepHoriz with ⟨_, left | right⟩ <;>
        rw [vertical.2] at * <;> omega)
    apply different
    apply Prod.ext
    · exact vertical.2.symm.trans sameFile.symm
    · apply Fin.ext
      have defenderRank : defender.2.val = 8 := by simp [defenderRow]
      change defender.2.val + 1 = target.2.val ∨ target.2.val + 1 = defender.2.val at targetRank
      omega
  · exact runnerLive (horizontal.1.trans defenderRow)

theorem follow_path_or_finish {board : Board} {runner defender next support : Cell}
    (runnerLive : runner.2 ≠ 8) (defenderRow : defender.2 = 8)
    (supportRow : support.2 = 8) (sideEdge : Open board defender support)
    (pathStep : Open board runner next) :
    PawnDest board ⟨runner, defender, true⟩ next ∨
      PawnDest board ⟨runner, defender, true⟩ support ∧ support.2 = 8 := by
  by_cases occupied : next = defender
  · subst next
    exact Or.inr ⟨Or.inr ⟨pathStep, sideEdge,
      by
        intro equal
        change support = runner at equal
        rw [← equal] at runnerLive
        exact runnerLive supportRow,
      Or.inr (no_straight_past_goal_row runnerLive defenderRow pathStep)⟩, supportRow⟩
  · exact Or.inl (Or.inl ⟨pathStep, occupied⟩)

/-- A remaining-wall charge pays for all future increases of static distance. -/
theorem potential_drops_without_wall
    {oldDistance afterReply oldWalls : Nat} (reduced : afterReply < oldDistance) :
    72 * oldWalls + afterReply < 72 * oldWalls + oldDistance := by omega

theorem potential_drops_after_wall
    {oldDistance oldWalls afterReply newWalls : Nat}
    (live : oldDistance > 0) (nextDistance : afterReply ≤ 72)
    (spent : newWalls < oldWalls) :
    72 * newWalls + afterReply < 72 * oldWalls + oldDistance := by omega

open SimpleGraph

def RouteLength (board : Board) (start : Cell) (count : Nat) : Prop :=
  ∃ finish, finish.2 = 8 ∧ ∃ path : (boardGraph board).Walk start finish, path.length = count

theorem shortest_route_exists {board : Board} {start : Cell}
    (route : ∃ finish, finish.2 = 8 ∧ (boardGraph board).Reachable start finish) :
    ∃ count, RouteLength board start count ∧ ∀ k, RouteLength board start k → count ≤ k := by
  classical
  have existsLength : ∃ count, RouteLength board start count := by
    obtain ⟨finish, row, ⟨path⟩⟩ := route
    exact ⟨path.length, finish, row, path, rfl⟩
  exact ⟨Nat.find existsLength, Nat.find_spec existsLength, fun _ => Nat.find_min' existsLength⟩

theorem shortest_route_bound {board : Board} {start : Cell} {count : Nat}
    (attained : RouteLength board start count)
    (minimal : ∀ k, RouteLength board start k → count ≤ k) :
    count ≤ 72 := by
  classical
  obtain ⟨finish, goal, path, rfl⟩ := attained
  have simple : path.IsPath := by
    have lengthLe := minimal path.bypass.length ⟨finish, goal, path.bypass, rfl⟩
    have unchanged := path.bypass_eq_self_of_length_le_length_bypass lengthLe
    exact unchanged ▸ path.bypass_isPath
  have notGoal (i : Fin path.length) : (path.getVert i.val).2.val < 8 := by
    by_contra! above
    have row : (path.getVert i.val).2 = 8 := Fin.ext (by omega)
    have shorter := minimal (path.take i.val).length ⟨path.getVert i.val, row, path.take i.val, rfl⟩
    rw [path.take_length i.val, min_eq_left i.isLt.le] at shorter
    omega
  let embed (i : Fin path.length) : Fin 9 × Fin 8 :=
    ((path.getVert i.val).1, ⟨(path.getVert i.val).2.val, notGoal i⟩)
  have injective : Function.Injective embed := by
    intro i j same
    apply Fin.ext
    apply simple.getVert_injOn i.isLt.le j.isLt.le
    have fileEq : (embed i).1 = (embed j).1 := congrArg (fun p : Fin 9 × Fin 8 => p.1) same
    have rankEq : (embed i).2.val = (embed j).2.val :=
      congrArg (fun p : Fin 9 × Fin 8 => p.2.val) same
    exact Prod.ext fileEq (Fin.ext rankEq)
  simpa using Fintype.card_le_of_injective embed injective

theorem shortest_route_pawn_step {board : Board} {runner defender support : Cell}
    {count : Nat} (live : runner.2 ≠ 8) (back : defender.2 = 8)
    (side : support.2 = 8) (guard : Open board defender support)
    (attained : RouteLength board runner count) :
    ∃ target, PawnDest board ⟨runner, defender, true⟩ target ∧
      (target.2 = 8 ∨ ∃ n < count, RouteLength board target n) := by
  obtain ⟨finish, row, path, rfl⟩ := attained
  cases path with
  | nil => exact False.elim (live row)
  | cons link path =>
    change Open board runner _ at link
    rcases follow_path_or_finish live back side guard link with moved | completed
    · exact ⟨_, moved, Or.inr ⟨path.length, by simp, ⟨finish, row, path, rfl⟩⟩⟩
    · exact ⟨support, completed.1, Or.inl completed.2⟩

def MinRoute (board : Board) (start : Cell) (count : Nat) : Prop :=
  RouteLength board start count ∧ ∀ n, RouteLength board start n → count ≤ n

theorem min_route_positive {board : Board} {start : Cell} {count : Nat}
    (live : start.2 ≠ 8) (distance : MinRoute board start count) :
    0 < count := by
  obtain ⟨finish, row, walk, length⟩ := distance.1
  by_contra! impossible
  have empty : walk.length = 0 := by omega
  have same := walk.eq_of_length_eq_zero empty
  exact live (same ▸ row)

theorem back_row_round {board : Board} {runner defender support : Cell}
    {count walls : Nat} (live : runner.2 ≠ 8) (back : defender.2 = 8)
    (side : support.2 = 8) (guard : Open board defender support)
    (distance : MinRoute board runner count) :
    ∃ target, PawnDest board ⟨runner, defender, true⟩ target ∧
      (target.2 = 8 ∨
        ∀ (after : Board) (wallsLeft next : Nat),
          (after = board ∧ wallsLeft = walls ∨ wallsLeft < walls) →
          MinRoute after target next →
          72 * wallsLeft + next < 72 * walls + count) := by
  obtain ⟨target, pawn, terminal | ⟨n, smaller, path⟩⟩ :=
    shortest_route_pawn_step live back side guard distance.1
  · exact ⟨target, pawn, Or.inl terminal⟩
  · refine ⟨target, pawn, Or.inr ?_⟩
    intro after wallsLeft next reply nextDistance
    rcases reply with ⟨rfl, rfl⟩ | spent
    · exact potential_drops_without_wall (lt_of_le_of_lt (nextDistance.2 _ path) smaller)
    · exact potential_drops_after_wall (min_route_positive live distance)
        (shortest_route_bound nextDistance.1 nextDistance.2) spent

theorem bounded_descent {potential : Nat → Nat} {finished : Nat → Prop}
    (livePositive : ∀ n, ¬ finished n → 0 < potential n)
    (drop : ∀ n, ¬ finished n → potential (n + 1) < potential n) :
    ∃ n ≤ potential 0, finished n := by
  classical
  by_contra! none
  have decrease (n : Nat) (before : n ≤ potential 0) :
      n + potential n ≤ potential 0 := by
    induction n with
    | zero => simp
    | succ n ih =>
      have previous : n ≤ potential 0 := by omega
      have bound := ih previous
      have next := drop n (none n previous)
      omega
  have last := decrease (potential 0) (Nat.le_refl _)
  have positive := livePositive (potential 0) (none (potential 0) (Nat.le_refl _))
  omega

#print axioms back_row_round
#print axioms bounded_descent
#print axioms shortest_route_bound
#print axioms shortest_route_pawn_step
#print axioms follow_path_or_finish
#print axioms potential_drops_after_wall

end Quoridor.BackRow
