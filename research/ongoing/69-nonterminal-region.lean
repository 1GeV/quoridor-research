import Mathlib.Combinatorics.SimpleGraph.Connectivity.Connected

namespace QuoridorPreparation

variable {Cell : Type} {reference actual augmented : SimpleGraph Cell}
variable {bGoal aGoal : Cell → Prop} {origin a b : Cell}

/-- An ordinary path with no defender goal as a destination. The origin in
    the game application is itself outside the defender's goal row. -/
def NonterminalReach (G : SimpleGraph Cell) (goal : Cell → Prop)
    (origin p : Cell) : Prop :=
  Relation.ReflTransGen (fun x y => G.Adj x y ∧ ¬ goal y) origin p

theorem ordinaryReplyStaysInRegion {q : Cell}
    (onlyDeletes : actual ≤ reference)
    (atB : NonterminalReach reference bGoal origin b)
    (reply : actual.Adj b q) (continues : ¬ bGoal q) :
    NonterminalReach reference bGoal origin q :=
  atB.tail ⟨onlyDeletes reply, continues⟩

/-- The augmented graph gives witnesses for both route tests in the actual
    layout after the candidate is placed. Compatibility and stock are
    separate game-rule checks. -/
theorem routesAfterCandidate {eligibleSquares : Set Cell}
    (included : augmented ≤ actual)
    (atB : NonterminalReach reference bGoal origin b)
    (eligible : b ∈ eligibleSquares)
    (aRoute : ∃ g, aGoal g ∧ augmented.Reachable a g)
    (bRoutes : ∀ p ∈ eligibleSquares,
      NonterminalReach reference bGoal origin p →
      ∃ g, bGoal g ∧ augmented.Reachable p g) :
    (∃ g, aGoal g ∧ actual.Reachable a g) ∧
    (∃ g, bGoal g ∧ actual.Reachable b g) := by
  obtain ⟨ga, ha, ra⟩ := aRoute
  obtain ⟨gb, hb, rb⟩ := bRoutes b eligible atB
  exact ⟨⟨ga, ha, ra.mono included⟩, ⟨gb, hb, rb.mono included⟩⟩

#print axioms ordinaryReplyStaysInRegion
#print axioms routesAfterCandidate

end QuoridorPreparation
