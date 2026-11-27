import Mathlib.Data.Finset.Basic
import Mathlib.Data.Set.Basic
import Mathlib.Combinatorics.SimpleGraph.Connectivity.Connected

/-!
# Bounded pawn histories under hidden wall deletions

The entry layout supplies a mask of open undirected edges. Only orthogonally
adjacent cells can use that mask. Later boards are obtained by subtracting
sets of edges. A state records the mover first and swaps the two roles every
ply. White aims for row 8 and Black for row 0 in zero-based coordinates.

The footprint records reads of entry-open edges. A query for an entry-closed
edge has a fixed negative answer under every subsequent deletion. At contact
the generator inspects the opponent's whole open neighbourhood, even when
straight-jump priority suppresses both diagonals.
-/

namespace Quoridor.WallEnvelope

abbrev Cell := Fin 9 × Fin 9
abbrev Edge := Finset Cell
abbrev Board := Set Edge

def edge (p q : Cell) : Edge := {p, q}

def UnitApart (a b : Fin 9) : Prop :=
  a.val + 1 = b.val ∨ b.val + 1 = a.val

def Adj (p q : Cell) : Prop :=
  (p.1 = q.1 ∧ UnitApart p.2 q.2) ∨ (p.2 = q.2 ∧ UnitApart p.1 q.1)

def Open (board : Board) (p q : Cell) : Prop := Adj p q ∧ edge p q ∈ board

structure State where
  own : Cell
  other : Cell
  whiteToMove : Bool

def goal (white : Bool) : Fin 9 := if white then 8 else 0

def Live (s : State) : Prop :=
  s.own ≠ s.other ∧ s.own.2 ≠ goal s.whiteToMove ∧ s.other.2 ≠ goal (!s.whiteToMove)

def advance (s : State) (dest : Cell) : State :=
  ⟨s.other, dest, !s.whiteToMove⟩

/-- For a two-edge path p-q-r, this selects its forward continuation. -/
def Straight (p q r : Cell) : Prop :=
  r ≠ p ∧ ((p.1 = q.1 ∧ q.1 = r.1) ∨ (p.2 = q.2 ∧ q.2 = r.2))

def PawnDest (board : Board) (s : State) (q : Cell) : Prop :=
  (Open board s.own q ∧ q ≠ s.other) ∨
  (Open board s.own s.other ∧ Open board s.other q ∧ q ≠ s.own ∧
    (Straight s.own s.other q ∨
      ¬ ∃ r, Open board s.other r ∧ Straight s.own s.other r))

def boardGraph (board : Board) : SimpleGraph Cell where
  Adj := Open board
  symm := by
    constructor
    rintro p q ⟨adjacent, present⟩
    refine ⟨?_, ?_⟩
    · rcases adjacent with ⟨same, apart⟩ | ⟨same, apart⟩
      · exact Or.inl ⟨same.symm, apart.symm⟩
      · exact Or.inr ⟨same.symm, apart.symm⟩
    · have eq : edge q p = edge p q := by simp [edge, Finset.pair_comm]
      simpa only [eq] using present
  loopless := by
    constructor
    rintro p ⟨adjacent, _⟩
    rcases adjacent with ⟨_, apart⟩ | ⟨_, apart⟩ <;>
      simp only [UnitApart] at apart <;> omega

/-- If both pawns still have a static route, the mover can always move
    its pawn, even with no walls to spend. -/
theorem exists_pawn_move_of_routes (board : Board) (s : State) (live : Live s)
    (ownRoute : ∃ g, g.2 = goal s.whiteToMove ∧ (boardGraph board).Reachable s.own g)
    (otherRoute : ∃ g, g.2 = goal (!s.whiteToMove) ∧ (boardGraph board).Reachable s.other g) :
    ∃ p, PawnDest board s p := by
  classical
  by_contra! stuck
  have onlyOther {p : Cell} (hop : Open board s.own p) : p = s.other := by
    by_contra away
    exact stuck p (Or.inl ⟨hop, away⟩)
  obtain ⟨ownGoal, ownGoalRow, ⟨ownPath⟩⟩ := ownRoute
  have contact : Open board s.own s.other := by
    cases ownPath with
    | nil => exact False.elim (live.2.1 ownGoalRow)
    | cons hop _ =>
      change Open board s.own _ at hop
      simpa only [onlyOther hop] using hop
  have onlyOwn {p : Cell} (hop : Open board s.other p) : p = s.own := by
    by_contra away
    by_cases straight : ∃ q, Open board s.other q ∧ Straight s.own s.other q
    · obtain ⟨q, edgeQ, straightQ⟩ := straight
      exact stuck q (Or.inr ⟨contact, edgeQ, straightQ.1, Or.inl straightQ⟩)
    · exact stuck p (Or.inr ⟨contact, hop, away, Or.inr straight⟩)
  have closedPair {p q : Cell} (mem : p = s.own ∨ p = s.other)
      (hop : (boardGraph board).Adj p q) : q = s.own ∨ q = s.other := by
    rcases mem with rfl | rfl
    · exact Or.inr (onlyOther hop)
    · exact Or.inl (onlyOwn hop)
  have pathStays {p q : Cell} (walk : (boardGraph board).Walk p q)
      (mem : p = s.own ∨ p = s.other) : q = s.own ∨ q = s.other := by
    induction walk with
    | nil => exact mem
    | cons hop _ ih => exact ih (closedPair mem hop)
  have ownGoalIsOther : ownGoal = s.other := by
    rcases pathStays ownPath (Or.inl rfl) with own | other
    · rw [own] at ownGoalRow
      exact False.elim (live.2.1 ownGoalRow)
    · exact other
  obtain ⟨g, target, ⟨path⟩⟩ := otherRoute
  have otherGoalIsOwn : g = s.own := by
    rcases pathStays path (Or.inr rfl) with own | other
    · exact own
    · rw [other] at target
      exact False.elim (live.2.2 target)
  rw [ownGoalIsOther] at ownGoalRow
  rw [otherGoalIsOwn] at target
  have adjacent := contact.1
  rcases adjacent with ⟨_, apart⟩ | ⟨eq, _⟩
  · unfold UnitApart at apart
    rw [target, ownGoalRow] at apart
    cases h : s.whiteToMove <;> simp [goal, h] at apart
  · rw [target, ownGoalRow] at eq
    cases h : s.whiteToMove <;> simp [goal, h] at eq

inductive Action where
  | pawn (dest : Cell)
  | stay

/-- With allowStay false this is the pawn-only transition relation. A stay
models the pawn projection of a turn spent on a wall when allowed. -/
def Step (allowStay : Prop) (board : Board) (s : State) : Action → State → Prop
  | .pawn q, t => Live s ∧ PawnDest board s q ∧ t = advance s q
  | .stay, t => Live s ∧ allowStay ∧ t = advance s s.own

/-- On the entry board allow a stay, an ordinary step, or any open second
edge out of an adjacent opponent except a return to the starting cell. -/
def Relaxed (entry : Board) (s t : State) : Prop :=
  Live s ∧ ∃ q, t = advance s q ∧
    (q = s.own ∨ (Open entry s.own q ∧ q ≠ s.other) ∨
     (Open entry s.own s.other ∧ Open entry s.other q ∧ q ≠ s.own))

theorem step_relaxed {entry board : Board} (sub : board ⊆ entry)
    {allowStay : Prop} {s t : State} {a : Action}
    (h : Step allowStay board s a t) : Relaxed entry s t := by
  have liftEdge {p q} (hp : Open board p q) : Open entry p q := ⟨hp.1, sub hp.2⟩
  cases a with
  | stay => exact ⟨h.1, s.own, h.2.2, Or.inl rfl⟩
  | pawn q =>
    obtain ⟨live, dest, ht⟩ := h
    refine ⟨live, q, ht, Or.inr ?_⟩
    rcases dest with ⟨op, ne⟩ | ⟨contact, op, ne, _⟩
    · exact Or.inl ⟨liftEdge op, ne⟩
    · exact Or.inr ⟨liftEdge contact, liftEdge op, ne⟩

/-- Each edge whose availability the generator inspects among entry-open
edges, including the edge behind the opponent whenever it exists and is open
at entry. The terminal state has no outgoing reads. -/
def Reads (entry : Board) (s : State) : Set Edge :=
  {e | Live s ∧ ((∃ q, Open entry s.own q ∧ e = edge s.own q) ∨
    (Open entry s.own s.other ∧ ∃ q, Open entry s.other q ∧ e = edge s.other q))}

theorem step_congr {entry b c : Board} {s t : State} {allowStay : Prop} {a : Action}
    (hb : b ⊆ entry) (hc : c ⊆ entry)
    (agree : ∀ e ∈ Reads entry s, e ∈ b ↔ e ∈ c) :
    Step allowStay b s a t ↔ Step allowStay c s a t := by
  cases a with
  | stay => rfl
  | pawn q =>
    change (Live s ∧ PawnDest b s q ∧ _) ↔ (Live s ∧ PawnDest c s q ∧ _)
    by_cases live : Live s
    · have query {p r : Cell} (read : Open entry p r → edge p r ∈ Reads entry s) :
          Open b p r ↔ Open c p r := by
        constructor
        · intro h
          exact ⟨h.1, (agree _ (read ⟨h.1, hb h.2⟩)).mp h.2⟩
        · intro h
          exact ⟨h.1, (agree _ (read ⟨h.1, hc h.2⟩)).mpr h.2⟩
      have first (r) : Open b s.own r ↔ Open c s.own r :=
        query fun op => ⟨live, Or.inl ⟨r, op, rfl⟩⟩
      by_cases contact : Open entry s.own s.other
      · have second (r) : Open b s.other r ↔ Open c s.other r :=
          query fun op => ⟨live, Or.inr ⟨contact, r, op, rfl⟩⟩
        simp only [PawnDest, first, second]
      · have nb : ¬ Open b s.own s.other := fun op => contact ⟨op.1, hb op.2⟩
        have nc : ¬ Open c s.own s.other := fun op => contact ⟨op.1, hc op.2⟩
        simp only [PawnDest, nb, nc, false_and, or_false, first]
    · simp [live]

inductive Reach (entry : Board) (root : State) : Nat → State → Prop where
  | start : Reach entry root 0 root
  | next {k s t} : Reach entry root k s → Relaxed entry s t → Reach entry root (k+1) t

/-- Union of all read sets at proper prefixes of relaxed traces of up to N plies. -/
def Footprint (entry : Board) (root : State) (N : Nat) : Set Edge :=
  {e | ∃ k < N, ∃ s, Reach entry root k s ∧ e ∈ Reads entry s}

/-- The board may depend on the whole action prefix, stored most recent first.
Remaining actions are supplied in chronological order. -/
abbrev Policy := List Action → Board

def Plays (allowStay : Prop) (boards : Policy) (past : List Action) (s : State) :
    List Action → Prop
  | [] => True
  | a :: tail => ∃ t, Step allowStay (boards past) s a t ∧
      Plays allowStay boards (a :: past) t tail

def Tree (allowStay : Prop) (boards : Policy) (root : State) (N : Nat) : Set (List Action) :=
  {xs | xs.length ≤ N ∧ Plays allowStay boards [] root xs}

/-- Any two history-dependent subboards agreeing on the entry footprint
give the same prefix tree through N plies. Actions determine successors. -/
theorem tree_congr (entry : Board) (root : State) (N : Nat) (allowStay : Prop)
    (b c : Policy) (hb : ∀ h, b h ⊆ entry) (hc : ∀ h, c h ⊆ entry)
    (agree : ∀ h e, e ∈ Footprint entry root N → (e ∈ b h ↔ e ∈ c h)) :
    Tree allowStay b root N = Tree allowStay c root N := by
  have traces (xs hist : List Action) (k : Nat) (s : State)
      (reach : Reach entry root k s) (bound : k + xs.length ≤ N) :
      Plays allowStay b hist s xs ↔ Plays allowStay c hist s xs := by
    induction xs generalizing hist k s with
    | nil => rfl
    | cons a xs ih =>
      simp only [List.length_cons] at bound
      have localEq (t) : Step allowStay (b hist) s a t ↔ Step allowStay (c hist) s a t :=
        step_congr (hb hist) (hc hist) fun e read =>
          agree hist e ⟨k, by omega, s, reach, read⟩
      constructor
      · rintro ⟨t, step, more⟩
        exact ⟨t, (localEq t).mp step, (ih (a :: hist) (k+1) t
          (.next reach (step_relaxed (hb hist) step)) (by omega)).mp more⟩
      · rintro ⟨t, step, more⟩
        exact ⟨t, (localEq t).mpr step, (ih (a :: hist) (k+1) t
          (.next reach (step_relaxed (hc hist) step)) (by omega)).mpr more⟩
  ext xs
  change (xs.length ≤ N ∧ _) ↔ (xs.length ≤ N ∧ _)
  exact and_congr_right fun bound => traces xs [] 0 root .start (by simpa using bound)

/-- Common deletions may touch the footprint. Only the additional hidden
deletions must miss it. Both masks may depend on the action history, which
also covers cumulative placements along each branch. -/
theorem hidden_deletions_tree_eq (entry : Board) (root : State) (N : Nat)
    (allowStay : Prop) (common hidden : Policy)
    (outside : ∀ hist e, e ∈ Footprint entry root N → e ∉ hidden hist) :
    Tree allowStay (fun h => entry \ common h) root N =
    Tree allowStay (fun h => (entry \ common h) \ hidden h) root N := by
  apply tree_congr entry
  · exact fun _ _ he => he.1
  · exact fun _ _ he => he.1.1
  · intro hist e he
    exact ⟨fun op => ⟨op, outside hist e he⟩, fun op => op.1⟩

#print axioms hidden_deletions_tree_eq
#print axioms exists_pawn_move_of_routes

end Quoridor.WallEnvelope
