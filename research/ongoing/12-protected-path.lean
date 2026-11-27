import Mathlib.Combinatorics.SimpleGraph.Connectivity.Connected

namespace Quoridor

open SimpleGraph

variable {V W : Type}

/-- The static path rule uses a walk to a target cell and ignores occupancy. -/
def HasRoute (G : SimpleGraph V) (goal : Set V) (p : V) : Prop :=
  ∃ target ∈ goal, G.Reachable p target

theorem HasRoute.mono {G H : SimpleGraph V} (sub : G ≤ H)
    {goal : Set V} {p : V} (route : HasRoute G goal p) :
    HasRoute H goal p := by
  obtain ⟨target, targetGoal, route⟩ := route
  exact ⟨target, targetGoal, Reachable.mono' sub p target route⟩

variable (initial : SimpleGraph V) (testWall : W → SimpleGraph V)
variable (goal : Set V) (route : Nat → V) (len : Nat)

/-- When an initially available wall cuts the suffix from i onward, the
    single-wall graph must fail the static route rule at route i. -/
def GuardsSuffix : Prop :=
  ∀ (w : W) (i j : Nat), i ≤ j → j < len →
    ¬ (testWall w).Adj (route j) (route (j + 1)) →
    ¬ HasRoute (testWall w) goal (route i)

def SuffixOpen (G : SimpleGraph V) (route : Nat → V) (i len : Nat) : Prop :=
  ∀ j, i ≤ j → j < len → G.Adj (route j) (route (j + 1))

theorem suffixOpen_after_legal_wall
    (guard : GuardsSuffix testWall goal route len)
    {w : W} {i : Nat} {result : SimpleGraph V}
    (contained : result ≤ testWall w)
    (legal : HasRoute result goal (route i))
    (exactDeletion : ∀ x y, initial.Adj x y → (testWall w).Adj x y → result.Adj x y)
    (old : SuffixOpen initial route i len) :
    SuffixOpen result route i len := by
  intro j after before
  apply exactDeletion _ _ (old j after before)
  by_contra cut
  exact guard w i j after before cut (legal.mono contained)

theorem suffixOpen_after_advance {G : SimpleGraph V} {i : Nat}
    (old : SuffixOpen G route i len) :
    SuffixOpen G route (i + 1) len := by
  intro j after before
  exact old j (by omega) before

#print axioms suffixOpen_after_legal_wall
#print axioms suffixOpen_after_advance

/-- At each edge only its departure cell is checked against a cutting wall. -/
def GuardsEachStep : Prop :=
  ∀ (w : W) (j : Nat), j < len →
    ¬ (testWall w).Adj (route j) (route (j + 1)) →
    ¬ HasRoute (testWall w) goal (route j)

theorem stepGuard_iff_suffixGuard :
    GuardsEachStep testWall goal route len ↔ GuardsSuffix testWall goal route len := by
  constructor
  · intro stepGuard w i j hij jlt cut fromStart
    have propagate (n : Nat) : i + n ≤ j →
        HasRoute (testWall w) goal (route (i + n)) := by
      induction n with
      | zero =>
        intro _
        simpa using fromStart
      | succ n ih =>
        intro within
        obtain ⟨g, gGoal, connects⟩ := ih (by omega)
        have there : HasRoute (testWall w) goal (route (i + n)) :=
          ⟨g, gGoal, connects⟩
        have forward : (testWall w).Adj (route (i + n)) (route (i + n + 1)) := by
          by_contra missing
          exact stepGuard w (i + n) (by omega) missing there
        exact ⟨g, gGoal, forward.symm.reachable.trans connects⟩
    have eq : i + (j - i) = j := by omega
    have atEdge := propagate (j - i) (by omega)
    exact stepGuard w j jlt cut (eq ▸ atEdge)
  · intro suffixGuard w j jlt cut
    exact suffixGuard w j j (Nat.le_refl j) jlt cut

#print axioms stepGuard_iff_suffixGuard

end Quoridor
