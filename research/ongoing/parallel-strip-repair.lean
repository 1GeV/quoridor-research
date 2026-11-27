import Mathlib.Combinatorics.SimpleGraph.Connectivity.Connected

namespace Quoridor.StripRepair

variable {Cell : Type} {strip : Set Cell}
variable {before after modelBefore modelAfter : SimpleGraph Cell}

theorem reachabilityOfStripRepair
    (beforeAgrees : before.induce strip = modelBefore.induce strip)
    (afterAgrees : after.induce strip = modelAfter.induce strip)
    (onlyDeletes : after ≤ before)
    (insideStrip : ∀ ⦃u v⦄, before.Adj u v → ¬ after.Adj u v →
      u ∈ strip ∧ v ∈ strip)
    (stripConnectivity : ∀ ⦃u v : strip⦄, (modelBefore.induce strip).Reachable u v →
      (modelAfter.induce strip).Reachable u v)
    (start goal : Cell) : before.Reachable start goal ↔ after.Reachable start goal := by
  classical
  let project : after.induce strip →g after :=
    ⟨Subtype.val, fun edge => edge⟩
  have simulate {u v : Cell} (prior : before.Adj u v) : after.Reachable u v := by
    by_cases kept : after.Adj u v
    · exact kept.reachable
    · obtain ⟨hu, hv⟩ := insideStrip prior kept
      have modelEdge : (modelBefore.induce strip).Adj ⟨u, hu⟩ ⟨v, hv⟩ := by
        rw [← beforeAgrees]
        exact prior
      have modelPath := stripConnectivity modelEdge.reachable
      rw [← afterAgrees] at modelPath
      exact modelPath.map project
  constructor
  · rintro ⟨path⟩
    induction path with
    | nil => exact .rfl
    | cons edge _ tail => exact (simulate edge).trans tail
  · intro path
    exact path.mono onlyDeletes

theorem routeOfStripRepair {goalBank : Set Cell} {start : Cell}
    (reachability : ∀ goal, before.Reachable start goal ↔ after.Reachable start goal)
    (hadRoute : ∃ goal ∈ goalBank, before.Reachable start goal) :
    ∃ goal ∈ goalBank, after.Reachable start goal := by
  obtain ⟨goal, inBank, route⟩ := hadRoute
  exact ⟨goal, inBank, (reachability goal).mp route⟩

#print axioms reachabilityOfStripRepair
#print axioms routeOfStripRepair

end Quoridor.StripRepair
