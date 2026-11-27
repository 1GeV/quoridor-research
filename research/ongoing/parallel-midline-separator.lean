import Mathlib.Data.Nat.Basic
import Lean.Elab.Tactic.Omega

namespace QuoridorMidline

variable {Cell : Type}

/-- A walk through open edges of the board before the race starts. -/
inductive Walk (openEdge : Cell → Cell → Prop) : Nat → Cell → Cell → Prop
  | nil (cell : Cell) : Walk openEdge 0 cell cell
  | cons {n : Nat} {start next finish : Cell} :
      openEdge start next → Walk openEdge n next finish →
      Walk openEdge (n + 1) start finish

theorem Walk.snoc {openEdge : Cell → Cell → Prop} {n : Nat} {a b c : Cell}
    (path : Walk openEdge n a b) (edge : openEdge b c) : Walk openEdge (n + 1) a c := by
  induction path with
  | nil _ => exact .cons edge (.nil _)
  | cons first _ ih => exact .cons first (ih edge)

/-- If the pocket's only exit is the middle square, the first exit consumes one
    edge before the remaining walk from the middle square. -/
theorem pocketDistance {openEdge : Cell → Cell → Prop} {inPocket : Cell → Prop}
    {middle start finish : Cell} {steps distance : Nat}
    (exitViaMiddle : ∀ {a b}, inPocket a → openEdge a b → ¬ inPocket b → b = middle)
    (startIn : inPocket start) (finishOutside : ¬ inPocket finish)
    (distanceBound : ∀ n, Walk openEdge n middle finish → distance ≤ n)
    (walk : Walk openEdge steps start finish) : distance + 1 ≤ steps := by
  classical
  induction walk with
  | nil _ => exact (finishOutside startIn).elim
  | @cons n a b _ edge tail ih =>
    by_cases nextIn : inPocket b
    · have previous := ih nextIn finishOutside distanceBound
      omega
    · have middleEq := exitViaMiddle startIn edge nextIn
      subst b
      exact Nat.succ_le_succ (distanceBound n tail)

/-- The possible opponent replies after its initial response to the pivot.
    A wall keeps its pawn still. Any jump requires adjacency to the mover.
    The edges here are those of the original board, so every later open edge
    satisfies the same predicate even if either player can still place walls. -/
def Reply (openEdge : Cell → Cell → Prop) (mover start finish : Cell) : Prop :=
  start = finish ∨ openEdge start finish ∨ openEdge start mover

/-- At index k the mover is k+1 edges along the prescribed shortest route.
    The opponent has had only k ordinary replies since the pivot response. -/
theorem noContactAlongEscape {openEdge : Cell → Cell → Prop}
    {inPocket : Cell → Prop} {middle : Cell} (mover opponent : Nat → Cell) {rounds : Nat}
    (exitViaMiddle : ∀ {a b}, inPocket a → openEdge a b → ¬ inPocket b → b = middle)
    (initial : inPocket (opponent 0))
    (outside : ∀ k, k ≤ rounds → ¬ inPocket (mover k))
    (shortest : ∀ k, k ≤ rounds → ∀ n, Walk openEdge n middle (mover k) → k + 1 ≤ n)
    (reply : ∀ k, k < rounds → Reply openEdge (mover k) (opponent k) (opponent (k + 1))) :
    ∀ k, k ≤ rounds →
      (∃ n ≤ k, Walk openEdge n (opponent 0) (opponent k)) ∧
      opponent k ≠ mover k ∧ ¬ openEdge (opponent k) (mover k) := by
  have walkTo (k : Nat) (within : k ≤ rounds) :
      ∃ n ≤ k, Walk openEdge n (opponent 0) (opponent k) := by
    induction k with
    | zero => exact ⟨0, le_rfl, .nil _⟩
    | succ k ih =>
      have current : k ≤ rounds := by omega
      obtain ⟨n, nLe, path⟩ := ih current
      rcases reply k (by omega) with same | step | adjacent
      · refine ⟨n, by omega, ?_⟩
        simpa only [← same] using path
      · exact ⟨n + 1, by omega, path.snoc step⟩
      · have bound := pocketDistance exitViaMiddle initial (outside k current)
          (shortest k current) (path.snoc adjacent)
        omega
  intro k within
  obtain ⟨n, nLe, path⟩ := walkTo k within
  refine ⟨⟨n, nLe, path⟩, ?_, ?_⟩
  · intro same
    have reaches : Walk openEdge n (opponent 0) (mover k) := by simpa only [← same] using path
    have bound := pocketDistance exitViaMiddle initial (outside k within) (shortest k within) reaches
    omega
  · intro adjacent
    have bound := pocketDistance exitViaMiddle initial (outside k within)
      (shortest k within) (path.snoc adjacent)
    omega

/-- After the initial reply the opponent starts in the pocket, so it needs at
    least one more ordinary move than the middle-square distance to its goal. -/
theorem opponentCannotFinish {openEdge : Cell → Cell → Prop}
    {inPocket isGoal : Cell → Prop} {middle start finish : Cell} {steps distance : Nat}
    (exitViaMiddle : ∀ {a b}, inPocket a → openEdge a b → ¬ inPocket b → b = middle)
    (startIn : inPocket start)
    (goalsOutside : ∀ cell, isGoal cell → ¬ inPocket cell)
    (distanceBound : ∀ cell, isGoal cell → ∀ n, Walk openEdge n middle cell → distance ≤ n)
    (time : steps ≤ distance) (walk : Walk openEdge steps start finish) :
    ¬ isGoal finish := by
  intro goal
  have bound := pocketDistance exitViaMiddle startIn
    (goalsOutside finish goal) (distanceBound finish goal) walk
  omega

#print axioms pocketDistance
#print axioms noContactAlongEscape
#print axioms opponentCannotFinish

end QuoridorMidline
