import Lean

namespace Quoridor.ReversePawn

inductive Dir where
  | east | west | north | south
  deriving DecidableEq

def opposite : Dir → Dir
  | .east => .west
  | .west => .east
  | .north => .south
  | .south => .north

def horizontal : Dir → Bool
  | .east | .west => true
  | .north | .south => false

def perpendicular (first second : Dir) : Prop :=
  horizontal first ≠ horizontal second

theorem opposite_involutive (dir : Dir) : opposite (opposite dir) = dir := by
  cases dir <;> rfl

theorem same_axis (dir : Dir) : horizontal (opposite dir) = horizontal dir := by
  cases dir <;> rfl

variable {Cell : Type}

structure Board (Cell : Type) where
  edge : Cell → Dir → Option Cell
  symmetric : ∀ {start dir finish},
    edge start dir = some finish ↔ edge finish (opposite dir) = some start

def Forward (board : Board Cell) (start other finish : Cell) : Prop :=
  (∃ dir, board.edge start dir = some finish ∧ finish ≠ other) ∨
    (∃ dir, board.edge start dir = some other ∧ board.edge other dir = some finish) ∨
    (∃ dir side, board.edge start dir = some other ∧
      board.edge other dir = none ∧ perpendicular dir side ∧ board.edge other side = some finish)

def Reverse (board : Board Cell) (start other finish : Cell) : Prop :=
  (∃ dir, board.edge finish dir = some start ∧ finish ≠ other) ∨
    (∃ contact, board.edge finish contact = some other ∧ board.edge other contact = some start) ∨
    (∃ contact origin, board.edge finish contact = some other ∧ board.edge other origin = some start ∧
      perpendicular contact origin ∧ board.edge other (opposite origin) = none)

theorem forward_iff_reverse (board : Board Cell) (start other finish : Cell) :
    Forward board start other finish ↔ Reverse board start other finish := by
  constructor
  · rintro (⟨dir, step, ne⟩ | ⟨dir, approach, landing⟩ | ⟨dir, side, approach, blocked, turn, landing⟩)
    · exact Or.inl ⟨opposite dir, board.symmetric.mp step, ne⟩
    · exact Or.inr (Or.inl ⟨opposite dir, board.symmetric.mp landing, board.symmetric.mp approach⟩)
    · refine Or.inr (Or.inr ⟨opposite side, opposite dir, board.symmetric.mp landing,
        board.symmetric.mp approach, ?_, ?_⟩)
      · simpa [perpendicular, same_axis] using Ne.symm turn
      · simpa [opposite_involutive] using blocked
  · rintro (⟨dir, step, ne⟩ | ⟨dir, landing, approach⟩ | ⟨contact, origin, landing, approach, turn, blocked⟩)
    · exact Or.inl ⟨opposite dir, board.symmetric.mp step, ne⟩
    · exact Or.inr (Or.inl ⟨opposite dir, board.symmetric.mp approach, board.symmetric.mp landing⟩)
    · refine Or.inr (Or.inr ⟨opposite origin, opposite contact, board.symmetric.mp approach,
        blocked, ?_, board.symmetric.mp landing⟩)
      simpa [perpendicular, same_axis] using Ne.symm turn

end Quoridor.ReversePawn

#print axioms Quoridor.ReversePawn.forward_iff_reverse
