import Lean

namespace Quoridor.Frontier

-- The list records the count of graph edges in each action by the runner.
-- A wall consumes a turn and contributes zero edges.
theorem edgeSumBound (edges : List Nat) (bound : Nat)
    (each : ∀ n ∈ edges, n ≤ bound) :
    edges.sum ≤ edges.length * bound := by
  induction edges with
  | nil => simp
  | cons n rest ih =>
    have first : n ≤ bound := each n (by simp)
    have later : ∀ m ∈ rest, m ≤ bound := by
      intro m hm
      exact each m (by simp [hm])
    have tail := ih later
    simp only [List.sum_cons, List.length_cons, Nat.add_mul, Nat.one_mul]
    omega

-- The JS search obtains the ordinary prefix from initial Manhattan separation.
-- Every traversed edge must belong to the starting layout as walls only delete edges.
theorem distanceCutoff (ordinary possibleJumps : List Nat) (distance : Nat)
    (ordinaryEdges : ∀ n ∈ ordinary, n ≤ 1)
    (jumpEdges : ∀ n ∈ possibleJumps, n ≤ 2)
    (tooFar : ordinary.length + 2 * possibleJumps.length < distance) :
    ¬distance ≤ ordinary.sum + possibleJumps.sum := by
  have before := edgeSumBound ordinary 1 ordinaryEdges
  have after := edgeSumBound possibleJumps 2 jumpEdges
  omega

end Quoridor.Frontier

#print axioms Quoridor.Frontier.distanceCutoff
