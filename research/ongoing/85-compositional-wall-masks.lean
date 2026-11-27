import Lean

namespace Quoridor.WallMasks

variable {Edge : Type}

/-- A required-open predicate and the single closed-edge test of an in-board diagonal.
    At a boundary the straight landing does not exist, so the blocker is absent. -/
structure Template (Edge : Type) where
  needsOpen : Edge → Prop
  blocker : Option Edge

def Template.legal (move : Template Edge) (closed : Edge → Prop) : Prop :=
  (∀ e, move.needsOpen e → ¬ closed e) ∧
    (∀ e, move.blocker = some e → closed e)

def add (base extra : Edge → Prop) (e : Edge) : Prop :=
  base e ∨ extra e

def allClosed {I : Type} (base : Edge → Prop) (extra : I → Edge → Prop)
    (e : Edge) : Prop :=
  base e ∨ ∃ i, extra i e

/-- A selected move that survives each addition alone survives their union. -/
theorem survivesUnion {I : Type} (move : Template Edge)
    (base : Edge → Prop) (extra : I → Edge → Prop)
    (atBase : move.legal base) (single : ∀ i, move.legal (add base (extra i))) :
    move.legal (allClosed base extra) := by
  constructor
  · intro e needs closed
    rcases closed with inBase | ⟨i, inExtra⟩
    · exact atBase.1 e needs inBase
    · exact (single i).1 e needs (Or.inr inExtra)
  · intro e isBlocker
    exact Or.inl (atBase.2 e isBlocker)

/-- Every move after a union was possible in the base board or after one addition. -/
theorem possibleAfterUnion {I : Type} (move : Template Edge)
    (base : Edge → Prop) (extra : I → Edge → Prop)
    (actual : move.legal (allClosed base extra)) :
    move.legal base ∨ ∃ i, move.legal (add base (extra i)) := by
  have atBaseOpen : ∀ e, move.needsOpen e → ¬ base e := by
    intro e needs closed
    exact actual.1 e needs (Or.inl closed)
  cases h : move.blocker with
  | none =>
    left
    refine ⟨atBaseOpen, ?_⟩
    intro e eq
    simp [h] at eq
  | some gate =>
    rcases actual.2 gate h with inBase | ⟨i, inExtra⟩
    · left
      refine ⟨atBaseOpen, ?_⟩
      intro e eq
      have same : gate = e := Option.some.inj (h.symm.trans eq)
      simpa [← same] using inBase
    · right
      refine ⟨i, ?_, ?_⟩
      · intro e needs closed
        rcases closed with inBase | inExtra'
        · exact atBaseOpen e needs inBase
        · exact actual.1 e needs (Or.inr ⟨i, inExtra'⟩)
      · intro e eq
        have same : gate = e := Option.some.inj (h.symm.trans eq)
        rw [← same]
        exact Or.inr inExtra

/-- An allowed set may include extra rank-decreasing destinations beyond base replies. -/
theorem replyAllowed {I : Type} (move : Template Edge) (base : Edge → Prop)
    (extra : I → Edge → Prop) (allowed : Prop)
    (atBase : move.legal base → allowed)
    (single : ∀ i, move.legal (add base (extra i)) → allowed)
    (actual : move.legal (allClosed base extra)) : allowed := by
  rcases possibleAfterUnion move base extra actual with legal | ⟨i, legal⟩
  · exact atBase legal
  · exact single i legal

end Quoridor.WallMasks

#print axioms Quoridor.WallMasks.survivesUnion
#print axioms Quoridor.WallMasks.possibleAfterUnion
