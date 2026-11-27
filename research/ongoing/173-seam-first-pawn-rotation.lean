import Mathlib.Combinatorics.SimpleGraph.Connectivity.Connected

namespace QuoridorSeam

variable {Cell : Type}

def HasRoute (G : SimpleGraph Cell) (goal : Cell → Prop) (x : Cell) : Prop :=
  ∃ y, goal y ∧ G.Reachable x y

theorem hasRoute_mono {G H : SimpleGraph Cell} (h : G ≤ H)
    {goal : Cell → Prop} {x : Cell} (route : HasRoute G goal x) : HasRoute H goal x := by
  obtain ⟨y, hy, path⟩ := route
  exact ⟨y, hy, path.mono h⟩

theorem hasRoute_across {G : SimpleGraph Cell} {goal : Cell → Prop} {x y : Cell}
    (edge : G.Adj x y) (route : HasRoute G goal x) : HasRoute G goal y := by
  obtain ⟨z, hz, path⟩ := route
  exact ⟨z, hz, edge.reachable.symm.trans path⟩

/-- Move B's first ordinary step forward past a block of B wall placements.
    The output conditions cover the shifted walls and A's shifted ordinary steps.
    Wall geometry and stock order are the same in both histories. -/
theorem rotateFirstOrdinaryStep
    (board : Nat → SimpleGraph Cell) (a : Nat → Cell) (bStart bEnd : Cell)
    (aGoal bGoal : Cell → Prop) (k : Nat)
    (deletions : ∀ i, board (i + 1) ≤ board i)
    (aSteps : ∀ i < k, (board (i + 1)).Adj (a i) (a (i + 1)))
    (aWallRoutes : ∀ i < k, HasRoute (board (i + 1)) aGoal (a i))
    (bRouteAtEnd : HasRoute (board k) bGoal bStart)
    (bStep : (board k).Adj bStart bEnd)
    (avoidsBEnd : ∀ i ≤ k, a i ≠ bEnd) :
    (board 0).Adj bStart bEnd ∧
    (∀ i < k, HasRoute (board (i + 1)) aGoal (a (i + 1)) ∧
      HasRoute (board (i + 1)) bGoal bEnd) ∧
    (∀ i < k, (board i).Adj (a i) (a (i + 1)) ∧ a (i + 1) ≠ bEnd) := by
  have antitoneStep : ∀ {i j : Nat}, i ≤ j → board j ≤ board i := by
    intro i j h
    induction h with
    | refl => exact le_rfl
    | step _ ih => exact le_trans (deletions _) ih
  have bRoute : HasRoute (board k) bGoal bEnd := hasRoute_across bStep bRouteAtEnd
  refine ⟨(antitoneStep (Nat.zero_le k)) bStep, ?_, ?_⟩
  · intro i hi
    exact ⟨hasRoute_across (aSteps i hi) (aWallRoutes i hi),
      hasRoute_mono (antitoneStep (Nat.succ_le_of_lt hi)) bRoute⟩
  · intro i hi
    exact ⟨deletions i (aSteps i hi), avoidsBEnd (i + 1) (Nat.succ_le_of_lt hi)⟩

#print axioms rotateFirstOrdinaryStep

end QuoridorSeam
