import Mathlib.Combinatorics.SimpleGraph.Connectivity.Connected

namespace Quoridor.RootTimedStop

variable {Cell Wall : Type}

theorem included_before_crossing
    (before final : Set Wall) (cutsCrossing : Wall → Prop)
    (persist : before ⊆ final) (crossingOpen : ∀ w ∈ before, ¬ cutsCrossing w) :
    before ⊆ {w | w ∈ final ∧ ¬ cutsCrossing w} := by
  intro w present
  exact ⟨persist present, crossingOpen w present⟩

theorem compatible_for_prefix
    (before final : Set Wall) (cutsCrossing conflicts : Wall → Prop)
    (within : before ⊆ {w | w ∈ final ∧ ¬ cutsCrossing w})
    (candidate : ∀ w ∈ final, ¬ cutsCrossing w → ¬ conflicts w) :
    ∀ w ∈ before, ¬ conflicts w := by
  intro w hw
  obtain ⟨finalMember, keepsRung⟩ := within hw
  exact candidate w finalMember keepsRung

open SimpleGraph

/-- A detour for each deleted rung works on every prefix that still
    contains the reference strip. In particular, both goal routes survive. -/
theorem preserve_route_by_prefix_detours
    {before after strip : SimpleGraph Cell} (subgraph : strip ≤ after)
    (detour : ∀ ⦃x y⦄, before.Adj x y → ¬ after.Adj x y → strip.Reachable x y)
    {start finish : Cell} (old : before.Reachable start finish) :
    after.Reachable start finish := by
  classical
  obtain ⟨path⟩ := old
  induction path with
  | nil => exact Reachable.refl _
  | @cons u v w step _ suffix =>
    by_cases survives : after.Adj u v
    · exact survives.reachable.trans suffix
    · exact ((detour step survives).mono subgraph).trans suffix

end Quoridor.RootTimedStop

#print axioms Quoridor.RootTimedStop.included_before_crossing
#print axioms Quoridor.RootTimedStop.preserve_route_by_prefix_detours
