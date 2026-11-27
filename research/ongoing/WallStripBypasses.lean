import Mathlib.Combinatorics.SimpleGraph.Connectivity.Connected
import Mathlib.Data.Finset.Interval
import Mathlib.Data.Fintype.Card
import Mathlib.Algebra.BigOperators.Group.Finset.Basic

namespace Quoridor.Strip

open SimpleGraph

/-- A local bypass for each old edge preserves every old route. -/
theorem reachable_after_edge_replacements {Cell : Type} {before after : SimpleGraph Cell}
    (replace : ∀ ⦃x y⦄, before.Adj x y → after.Reachable x y)
    {start finish : Cell} (route : before.Reachable start finish) :
    after.Reachable start finish := by
  obtain ⟨walk⟩ := route
  induction walk with
  | nil => exact Reachable.refl _
  | cons edge _ tail =>
    exact (replace edge).trans tail

/-- Test only removed edges. A replacement can be wholly contained in a local strip. -/
theorem preserve_goal_routes {Cell : Type} {before after strip : SimpleGraph Cell}
    (subgraph : strip ≤ after)
    (replace : ∀ ⦃x y⦄, before.Adj x y → ¬ after.Adj x y → strip.Reachable x y)
    {goal : Set Cell} {start : Cell}
    (route : ∃ finish ∈ goal, before.Reachable start finish) :
    ∃ finish ∈ goal, after.Reachable start finish := by
  obtain ⟨finish, mem, walk⟩ := route
  refine ⟨finish, mem, reachable_after_edge_replacements ?_ walk⟩
  intro x y edge
  classical
  by_cases unchanged : after.Adj x y
  · exact Adj.reachable unchanged
  · exact Reachable.mono' subgraph x y (replace edge unchanged)

open scoped BigOperators

/-- Charged turns do not increase the rank. Other turns increase it by at most one. -/
theorem progress_bound (rank : Nat → Nat) (charged : Nat → Bool) (n : Nat)
    (step : ∀ i < n, rank (i + 1) ≤ rank i + if charged i then 0 else 1) :
    rank n + (∑ i ∈ Finset.range n, if charged i then 1 else 0) ≤ rank 0 + n := by
  induction n with
  | zero => simp
  | succ n ih =>
    have prev := ih (fun i hi => step i (by omega))
    have last := step n (by omega)
    rw [Finset.sum_range_succ]
    cases choice : charged n <;> simp_all <;> omega

#print axioms preserve_goal_routes
#print axioms progress_bound

end Quoridor.Strip
