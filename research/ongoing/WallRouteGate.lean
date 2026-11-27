import Mathlib.Combinatorics.SimpleGraph.Connectivity.Connected

namespace Quoridor.Gate

open SimpleGraph

variable {Cell : Type}

theorem walk_stays {G : SimpleGraph Cell} {region : Set Cell}
    (closed : ∀ ⦃u v⦄, G.Adj u v → u ∈ region → v ∈ region)
    {start finish : Cell} (walk : G.Walk start finish) :
    start ∈ region → finish ∈ region := by
  induction walk with
  | nil => exact id
  | cons step _ rest =>
    intro inside
    exact rest (closed step inside)

-- A cut certificate is checked on the board before the omitted walls.
def UniqueExit (reference : SimpleGraph Cell) (region : Set Cell) (inside outside : Cell) :
    Prop :=
  ∀ ⦃x y⦄, reference.Adj x y → x ∈ region → y ∉ region → x = inside ∧ y = outside

theorem exit_open_of_legal_route
    {reference actual : SimpleGraph Cell} (subboard : actual ≤ reference)
    {region goal : Set Cell} {start inside outside : Cell}
    (unique : UniqueExit reference region inside outside)
    (startMem : start ∈ region)
    (goalOutside : ∀ g ∈ goal, g ∉ region)
    (route : ∃ g ∈ goal, actual.Reachable start g) :
    actual.Adj inside outside := by
  classical
  by_contra absent
  obtain ⟨g, hgoal, ⟨walk⟩⟩ := route
  apply goalOutside g hgoal
  refine walk_stays ?_ walk startMem
  intro u v adj uMem
  by_contra vOutside
  obtain ⟨rfl, rfl⟩ := unique (subboard adj) uMem vOutside
  exact absent adj

-- A list of cuts can retain several edges at once under arbitrary further deletions.
theorem required_edges_open
    {reference actual : SimpleGraph Cell} (subboard : actual ≤ reference)
    {goal : Set Cell} {start : Cell} {required : Cell → Cell → Prop}
    (witness : ∀ ⦃inside outside⦄, required inside outside →
      ∃ region : Set Cell, start ∈ region ∧
        (∀ g ∈ goal, g ∉ region) ∧ UniqueExit reference region inside outside)
    (route : ∃ g ∈ goal, actual.Reachable start g) :
    ∀ ⦃inside outside⦄, required inside outside → actual.Adj inside outside := by
  intro inside outside needsEdge
  obtain ⟨region, startMem, goalOutside, unique⟩ := witness needsEdge
  exact exit_open_of_legal_route subboard unique startMem goalOutside route

#print axioms exit_open_of_legal_route
#print axioms required_edges_open

end Quoridor.Gate
