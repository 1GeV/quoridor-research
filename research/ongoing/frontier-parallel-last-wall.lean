import Lean

namespace Quoridor.ParallelLastWall

/- A lane-set is represented extensionally here (a predicate on layouts).
   A bounded implementation realizes these predicates with bitsets.
   The same list of potential actions covers all layouts, with a separate
   legality predicate per layout. -/
inductive Kind where
  | won | lost | attack | defend

variable {State Layout Action : Type}

def scalar (kind : State → Kind) (potential : State → List Action)
    (legal : Layout → State → Action → Prop) (next : State → Action → State)
    (layout : Layout) : Nat → State → Prop
  | 0, s => kind s = .won
  | n + 1, s => match kind s with
    | .won => True
    | .lost => False
    | .attack => ∃ a ∈ potential s, legal layout s a ∧ scalar kind potential legal next layout n (next s a)
    | .defend => (∃ a ∈ potential s, legal layout s a) ∧
        ∀ a ∈ potential s, legal layout s a → scalar kind potential legal next layout n (next s a)

/- Union of legal winning lanes on attacker's turn; on defender's turn,
   discard the union of legal losing lanes, and require some legal reply. -/
def packed (kind : State → Kind) (potential : State → List Action)
    (legal : Layout → State → Action → Prop) (next : State → Action → State) :
    Nat → State → Layout → Prop
  | 0, s => fun _ => kind s = .won
  | n + 1, s => fun g => match kind s with
    | .won => True
    | .lost => False
    | .attack => ∃ a ∈ potential s, legal g s a ∧ packed kind potential legal next n (next s a) g
    | .defend => (∃ a ∈ potential s, legal g s a) ∧
        ¬ ∃ a ∈ potential s, legal g s a ∧ ¬ packed kind potential legal next n (next s a) g

theorem laneEquivalence (kind : State → Kind) (potential : State → List Action)
    (legal : Layout → State → Action → Prop) (next : State → Action → State)
    (layout : Layout) (n : Nat) (s : State) :
    packed kind potential legal next n s layout ↔ scalar kind potential legal next layout n s := by
  classical
  induction n generalizing s with
  | zero => rfl
  | succ n ih =>
    cases h : kind s with
    | won => simp [packed, scalar, h]
    | lost => simp [packed, scalar, h]
    | attack => simp only [packed, scalar, h, ih]
    | defend =>
      simp only [packed, scalar, h, ih]
      constructor
      · intro ⟨existsMove, noLosing⟩
        refine ⟨existsMove, ?_⟩
        intro a ha hLegal
        exact Classical.byContradiction (fun hLoss => noLosing ⟨a, ha, hLegal, hLoss⟩)
      · intro ⟨existsMove, allWin⟩
        refine ⟨existsMove, ?_⟩
        rintro ⟨a, ha, hLegal, hLoss⟩
        exact hLoss (allWin a ha hLegal)

-- A placement is a whole turn. The caller passes the post-placement state
-- and the remaining horizon. Any field omitted from the layout index must
-- agree already in the post-placement state.
theorem wallCoverage (kind : State → Kind) (potential : State → List Action)
    (legal : Layout → State → Action → Prop) (next : State → Action → State)
    (wallLegal : Layout → Prop) (ply : Nat) (after : State) :
    (¬ ∃ g, wallLegal g ∧ ¬ packed kind potential legal next ply after g) ↔
      ∀ g, wallLegal g → scalar kind potential legal next g ply after := by
  classical
  constructor
  · intro h g hg
    apply (laneEquivalence kind potential legal next g ply after).mp
    exact Classical.byContradiction (fun hFalse => h ⟨g, hg, hFalse⟩)
  · intro h
    rintro ⟨g, hg, hFalse⟩
    exact hFalse ((laneEquivalence kind potential legal next g ply after).mpr (h g hg))

end Quoridor.ParallelLastWall

#print axioms Quoridor.ParallelLastWall.laneEquivalence
#print axioms Quoridor.ParallelLastWall.wallCoverage
