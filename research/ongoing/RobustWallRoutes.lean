import Mathlib.Combinatorics.SimpleGraph.Connectivity.Connected

namespace Quoridor.RobustWallRoutes

variable {Cell : Type}

/-- Checking detours on a common subgraph suffices for every concrete board
which contains that subgraph after the wall placement. -/
theorem preserveReachable
    (before after commonAfter : SimpleGraph Cell)
    (commonSubgraph : commonAfter ≤ after)
    (detours : ∀ {u v}, before.Adj u v → ¬ after.Adj u v →
      commonAfter.Reachable u v)
    {start goal : Cell} (previous : before.Reachable start goal) :
    after.Reachable start goal := by
  classical
  obtain ⟨path⟩ := previous
  induction path with
  | nil => exact .rfl
  | @cons u v w first _ next =>
    by_cases openAfter : after.Adj u v
    · exact openAfter.reachable.trans next
    · exact ((detours first openAfter).mono commonSubgraph).trans next

/-- In Quoridor, route legality means that each pawn can reach some cell
on its goal row. The opponent's pawn is ignored for these static routes.
A common surviving route, or detours for all removed edges, suffices for
every represented layout. Geometry and available wall stock are checked
separately. -/
theorem preserveGoalRoutes
    (before after commonAfter : SimpleGraph Cell)
    (commonSubgraph : commonAfter ≤ after)
    (a b : Cell) (goalA goalB : Cell → Prop)
    (previousA : ∃ endpoint, goalA endpoint ∧ before.Reachable a endpoint)
    (previousB : ∃ endpoint, goalB endpoint ∧ before.Reachable b endpoint)
    (certificate :
      (∀ {u v}, before.Adj u v → ¬ after.Adj u v → commonAfter.Reachable u v) ∨
      ((∃ endpoint, goalA endpoint ∧ commonAfter.Reachable a endpoint) ∧
       (∃ endpoint, goalB endpoint ∧ commonAfter.Reachable b endpoint))) :
    (∃ endpoint, goalA endpoint ∧ after.Reachable a endpoint) ∧
    (∃ endpoint, goalB endpoint ∧ after.Reachable b endpoint) := by
  rcases certificate with detours | ⟨⟨ga, ha, pa⟩, ⟨gb, hb, pb⟩⟩
  · obtain ⟨ga, ha, pa⟩ := previousA
    obtain ⟨gb, hb, pb⟩ := previousB
    exact ⟨⟨ga, ha, preserveReachable before after commonAfter commonSubgraph
        (fun edge removed => detours edge removed) pa⟩,
      ⟨gb, hb, preserveReachable before after commonAfter commonSubgraph
        (fun edge removed => detours edge removed) pb⟩⟩
  · exact ⟨⟨ga, ha, pa.mono commonSubgraph⟩, ⟨gb, hb, pb.mono commonSubgraph⟩⟩

#print axioms preserveGoalRoutes

end Quoridor.RobustWallRoutes
