import «03-root-certificates»
import PawnWallEnvelope
import Mathlib.Data.Fintype.Powerset
import Mathlib.Data.Fintype.Prod
import Mathlib.Data.Fintype.Basic
import Mathlib.Data.Finset.Card

namespace Quoridor.Standard

open WallEnvelope (Board Cell Edge edge Open PawnDest boardGraph)

-- The board uses zero-based (file, rank) coordinates. A goes toward rank 8.
-- The Boolean in a wall anchor is true for a vertical wall.
abbrev Wall := Bool × Fin 8 × Fin 8
abbrev Stock := Fin 11

def cuts (w : Wall) : Finset Edge :=
  let (vertical, col, row) := w
  let base := (col.castSucc, row.castSucc)
  let right := (col.succ, row.castSucc)
  let above := (col.castSucc, row.succ)
  let diagonal := (col.succ, row.succ)
  if vertical then {edge base right, edge above diagonal}
  else {edge base above, edge right diagonal}

def Conflict (x y : Wall) : Prop :=
  (x.2 = y.2 ∧ x.1 ≠ y.1) ∨ ∃ e ∈ cuts x, e ∈ cuts y

def WallFits (layout : Finset Wall) (w : Wall) : Prop :=
  w ∉ layout ∧ ∀ other ∈ layout, ¬ Conflict w other

def BoardOf (layout : Finset Wall) : Board :=
  {e | ∀ w ∈ layout, e ∉ cuts w}

structure Position where
  a : Cell
  b : Cell
  aToMove : Bool
  aStock : Stock
  bStock : Stock
  walls : Finset Wall

def positionEquiv : (Cell × Cell × Bool × Stock × Stock × Finset Wall) ≃ Position where
  toFun s := ⟨s.1, s.2.1, s.2.2.1, s.2.2.2.1, s.2.2.2.2.1, s.2.2.2.2.2⟩
  invFun s := (s.a, s.b, s.aToMove, s.aStock, s.bStock, s.walls)
  left_inv _ := rfl
  right_inv _ := rfl

instance : Fintype Position := Fintype.ofEquiv _ positionEquiv

def HasRoute (layout : Finset Wall) (start : Cell) (target : Fin 9) : Prop :=
  ∃ finish, finish.2 = target ∧ (boardGraph (BoardOf layout)).Reachable start finish

def Valid (s : Position) : Prop :=
  s.a ≠ s.b ∧ ¬ (s.a.2 = 8 ∧ s.b.2 = 0) ∧
    HasRoute s.walls s.a 8 ∧ HasRoute s.walls s.b 0

/-- Auxiliary invariants such as the ownership count and pairwise wall
    compatibility hold on histories from the standard initial state.
    The live-state proof only needs pawn separation and route legality. -/
abbrev LegalPosition := {s : Position // Valid s}

noncomputable instance : Fintype LegalPosition := Fintype.ofFinite _

def terminal (s : Position) : Option Player :=
  if s.a.2 = 8 then some .A else if s.b.2 = 0 then some .B else none

def mover (s : Position) : Player := if s.aToMove then .A else .B

def pawnState (s : Position) : WallEnvelope.State :=
  if s.aToMove then ⟨s.a, s.b, true⟩ else ⟨s.b, s.a, false⟩

def playPawn (s : Position) (target : Cell) : Position :=
  if s.aToMove then {s with a := target, aToMove := false}
  else {s with b := target, aToMove := true}

def spend (stock : Stock) : Stock := ⟨stock.val - 1, by omega⟩

def playWall (s : Position) (wall : Wall) : Position :=
  if s.aToMove then
    {s with walls := insert wall s.walls, aToMove := false, aStock := spend s.aStock}
  else
    {s with walls := insert wall s.walls, aToMove := true, bStock := spend s.bStock}

def moverStock (s : Position) : Stock := if s.aToMove then s.aStock else s.bStock

def Move (s t : Position) : Prop :=
  terminal s = none ∧
    ((∃ target, PawnDest (BoardOf s.walls) (pawnState s) target ∧ t = playPawn s target) ∨
     (∃ wall, 0 < (moverStock s).val ∧ WallFits s.walls wall ∧
       HasRoute (insert wall s.walls) s.a 8 ∧ HasRoute (insert wall s.walls) s.b 0 ∧
       t = playWall s wall))

def arena : Arena LegalPosition :=
  ⟨fun s => mover s.val, fun s => terminal s.val, fun s t => Move s.val t.val⟩

theorem not_goal_if_live {s : Position} (l : terminal s = none) : s.a.2 ≠ 8 ∧ s.b.2 ≠ 0 := by
  simpa [terminal, apply_ite Option.isNone] using congrArg Option.isNone l

theorem pawn_dest_properties {board : Board} {s : WallEnvelope.State} {dest : Cell}
    (h : PawnDest board s dest) :
    dest ≠ s.other ∧ (boardGraph board).Reachable s.own dest := by
  rcases h with ⟨enter, ne⟩ | ⟨enter, exit, _, _⟩
  · exact ⟨ne, SimpleGraph.Adj.reachable enter⟩
  · have exitGraph : (boardGraph board).Adj s.other dest := exit
    have enterGraph : (boardGraph board).Adj s.own s.other := enter
    exact ⟨fun eq => exitGraph.ne eq.symm, enterGraph.reachable.trans exitGraph.reachable⟩

theorem static_route_after_pawn {layout : Finset Wall} {p q : Cell} {target : Fin 9}
    (move : (boardGraph (BoardOf layout)).Reachable p q) (prior : HasRoute layout p target) :
    HasRoute layout q target := by
  obtain ⟨finish, row, path⟩ := prior
  exact ⟨finish, row, move.symm.trans path⟩

theorem pawn_moves_preserve_valid {s : Position} {target : Cell}
    (valid : Valid s) (live : terminal s = none)
    (step : PawnDest (BoardOf s.walls) (pawnState s) target) :
    Valid (playPawn s target) := by
  have ⟨aLive, bLive⟩ := not_goal_if_live live
  obtain ⟨_, _, aRoute, bRoute⟩ := valid
  have ⟨different, reachable⟩ := pawn_dest_properties step
  cases turn : s.aToMove
  · simp only [pawnState, turn, Bool.false_eq_true, if_false] at different reachable
    simp only [playPawn, turn, Bool.false_eq_true, if_false]
    exact ⟨Ne.symm different, fun both => aLive both.1, aRoute,
      static_route_after_pawn reachable bRoute⟩
  · simp only [pawnState, turn, if_true] at different reachable
    simp only [playPawn, turn, if_true]
    exact ⟨different, fun both => bLive both.2, static_route_after_pawn reachable aRoute, bRoute⟩

theorem standardArenaActive (s : LegalPosition) (live : arena.terminal s = none) :
    ∃ t, arena.step s t := by
  change terminal s.val = none at live
  have ⟨aLive, bLive⟩ := not_goal_if_live live
  have ⟨separate, _, aRoute, bRoute⟩ := s.property
  have hasPawn : ∃ dest, PawnDest (BoardOf s.val.walls) (pawnState s.val) dest := by
    apply WallEnvelope.exists_pawn_move_of_routes
    · cases turn : s.val.aToMove <;>
        simp [pawnState, turn, WallEnvelope.Live, WallEnvelope.goal,
          separate, Ne.symm separate, aLive, bLive]
    · cases turn : s.val.aToMove
      · simpa [HasRoute, pawnState, turn, WallEnvelope.goal] using bRoute
      · simpa [HasRoute, pawnState, turn, WallEnvelope.goal] using aRoute
    · cases turn : s.val.aToMove
      · simpa [HasRoute, pawnState, turn, WallEnvelope.goal] using aRoute
      · simpa [HasRoute, pawnState, turn, WallEnvelope.goal] using bRoute
  obtain ⟨target, step⟩ := hasPawn
  refine ⟨⟨playPawn s.val target, pawn_moves_preserve_valid s.property live step⟩, ?_⟩
  exact ⟨live, Or.inl ⟨target, step, rfl⟩⟩

theorem standardPositionOutcome (s : LegalPosition) :
    (FiniteWin arena .A s ∧ ¬ FiniteWin arena .B s) ∨
    (FiniteWin arena .B s ∧ ¬ FiniteWin arena .A s) ∨
    ∃ (a : SafetyCertificate arena .B) (b : SafetyCertificate arena .A), a.domain s ∧ b.domain s :=
  finiteArenaOutcome arena standardArenaActive s

def WallInvariant (s : Position) : Prop :=
  s.walls.card + s.aStock.val + s.bStock.val = 20 ∧
    ∀ u ∈ s.walls, ∀ v ∈ s.walls, u ≠ v → ¬ Conflict u v

theorem conflict_symm {u v : Wall} (conflict : Conflict u v) : Conflict v u := by
  rcases conflict with ⟨anchor, orientation⟩ | ⟨e, hu, hv⟩
  · exact Or.inl ⟨anchor.symm, Ne.symm orientation⟩
  · exact Or.inr ⟨e, hv, hu⟩

theorem pairwise_insert {layout : Finset Wall} {wall : Wall} (fits : WallFits layout wall)
    (old : ∀ u ∈ layout, ∀ v ∈ layout, u ≠ v → ¬ Conflict u v) :
    ∀ u ∈ insert wall layout, ∀ v ∈ insert wall layout, u ≠ v → ¬ Conflict u v := by
  intro u hu v hv ne conflicting
  rw [Finset.mem_insert] at hu hv
  rcases hu with rfl | hu
  · rcases hv with rfl | hv
    · exact ne rfl
    · exact fits.2 v hv conflicting
  · rcases hv with rfl | hv
    · exact fits.2 u hu (conflict_symm conflicting)
    · exact old u hu v hv ne conflicting

theorem move_preserves_wall_invariant {s t : Position} (step : Move s t)
    (invariant : WallInvariant s) : WallInvariant t := by
  rcases step.2 with ⟨target, _, rfl⟩ | ⟨wall, stock, fits, _, _, rfl⟩
  · cases turn : s.aToMove <;>
      simpa [WallInvariant, playPawn, turn] using invariant
  · have cardinal := Finset.card_insert_of_notMem fits.1
    have compatible := pairwise_insert fits invariant.2
    have count := invariant.1
    cases turn : s.aToMove
    · simp [moverStock, turn] at stock
      simp only [WallInvariant, playWall, turn, Bool.false_eq_true, if_false, spend, cardinal]
      exact ⟨by omega, compatible⟩
    · simp [moverStock, turn] at stock
      simp only [WallInvariant, playWall, turn, if_true, spend, cardinal]
      exact ⟨by omega, compatible⟩

theorem empty_vertical_walk (column : Fin 9) (height : Nat) (inside : height < 9) :
    (boardGraph (BoardOf ∅)).Reachable (column, 0) (column, ⟨height, inside⟩) := by
  induction height with
  | zero => exact .rfl
  | succ n ih =>
    have lower : n < 9 := by omega
    have vertical : (boardGraph (BoardOf ∅)).Adj (column, ⟨n, lower⟩)
        (column, ⟨n + 1, inside⟩) := by
      change Open (BoardOf ∅) _ _
      exact ⟨Or.inl ⟨rfl, Or.inl rfl⟩, by simp [BoardOf]⟩
    exact (ih lower).trans vertical.reachable

def rootPosition : Position := ⟨(4, 0), (4, 8), true, 10, 10, ∅⟩

theorem root_valid : Valid rootPosition := by
  have path := empty_vertical_walk 4 8 (by decide)
  exact ⟨by decide, by decide, ⟨(4, 8), rfl, path⟩, ⟨(4, 0), rfl, path.symm⟩⟩

def root : LegalPosition := ⟨rootPosition, root_valid⟩

theorem root_wall_invariant : WallInvariant root.val := by
  simp [root, rootPosition, WallInvariant]

theorem standardOpeningOutcome :
    (FiniteWin arena .A root ∧ ¬ FiniteWin arena .B root) ∨
    (FiniteWin arena .B root ∧ ¬ FiniteWin arena .A root) ∨
    ∃ (a : SafetyCertificate arena .B) (b : SafetyCertificate arena .A),
      a.domain root ∧ b.domain root :=
  standardPositionOutcome root

#print axioms standardPositionOutcome
#print axioms move_preserves_wall_invariant
#print axioms standardOpeningOutcome

end Quoridor.Standard
