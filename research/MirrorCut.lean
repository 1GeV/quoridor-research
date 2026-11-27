/- The graph-cut part of the mirror-wall obstruction. Built with Lean 4 core. -/
universe u

namespace Quoridor
variable {Vertex : Type u}

inductive Reaches (edge : Vertex → Vertex → Prop) (start : Vertex) : Vertex → Prop
  | stay : Reaches edge start start
  | advance {via dest : Vertex} :
      Reaches edge start via → edge via dest → Reaches edge start dest

def Without (edge removed : Vertex → Vertex → Prop) (x y : Vertex) : Prop :=
  edge x y ∧ ¬ removed x y

theorem staysIn {edge : Vertex → Vertex → Prop} {start dest : Vertex}
    (inside : Vertex → Prop) (startInside : inside start)
    (closed : ∀ {x y}, inside x → edge x y → inside y)
    (path : Reaches edge start dest) : inside dest := by
  induction path with
  | stay => exact startInside
  | advance _ step previousInside => exact closed previousInside step

/-- The usual reachability/cut duality stated for two sets of deleted edges. -/
theorem jointCut_iff (openEdge wall mirrorWall : Vertex → Vertex → Prop)
    (start : Vertex) (goal : Vertex → Prop) :
    (¬ ∃ dest, goal dest ∧
       Reaches (Without openEdge (fun x y => wall x y ∨ mirrorWall x y)) start dest)
    ↔
    (∃ inside : Vertex → Prop, inside start ∧
       (∀ dest, inside dest → ¬ goal dest) ∧
       (∀ x y, inside x → ¬ inside y → openEdge x y → wall x y ∨ mirrorWall x y)) := by
  classical
  let edge := Without openEdge (fun x y => wall x y ∨ mirrorWall x y)
  constructor
  · intro unreachable
    refine ⟨Reaches edge start, Reaches.stay, ?_, ?_⟩
    · intro dest path goalAtDest
      exact unreachable ⟨dest, goalAtDest, path⟩
    · intro x y path noPath openXY
      apply Classical.byContradiction
      intro outsideDeleted
      exact noPath (.advance path ⟨openXY, outsideDeleted⟩)
  · rintro ⟨inside, startInside, noGoal, deleted⟩ ⟨dest, goalAtDest, path⟩
    apply noGoal dest _ goalAtDest
    refine staysIn inside startInside ?_ path
    intro x y insideX step
    apply Classical.byContradiction
    intro outsideY
    exact step.2 (deleted x y insideX outsideY step.1)

/-- A graph automorphism preserving the open edges and taking one deletion
    set and target to the other transports a surviving path. -/
theorem transportPath {edge other : Vertex → Vertex → Prop}
    (mirror : Vertex → Vertex)
    (mapsEdges : ∀ {x y}, edge x y → other (mirror x) (mirror y))
    {start dest : Vertex} (path : Reaches edge start dest) :
    Reaches other (mirror start) (mirror dest) := by
  induction path with
  | stay => exact .stay
  | advance _ step previous => exact .advance previous (mapsEdges step)

end Quoridor

#print axioms Quoridor.jointCut_iff
#print axioms Quoridor.transportPath
namespace Quoridor
variable {Vertex : Type u}

def CanReach (edge : Vertex → Vertex → Prop) (start : Vertex)
    (goal : Vertex → Prop) : Prop :=
  ∃ dest, goal dest ∧ Reaches edge start dest

theorem canReach_mirror_iff (mirror : Vertex → Vertex)
    (involutive : ∀ x, mirror (mirror x) = x)
    (edge otherEdge : Vertex → Vertex → Prop)
    (goal otherGoal : Vertex → Prop)
    (mapsEdge : ∀ x y, edge x y ↔ otherEdge (mirror x) (mirror y))
    (mapsGoal : ∀ x, goal x ↔ otherGoal (mirror x))
    (start : Vertex) :
    CanReach edge start goal ↔ CanReach otherEdge (mirror start) otherGoal := by
  constructor
  · rintro ⟨dest, atGoal, path⟩
    exact ⟨mirror dest, (mapsGoal dest).mp atGoal,
           transportPath mirror (fun step => (mapsEdge _ _).mp step) path⟩
  · rintro ⟨dest, atGoal, path⟩
    have backEdge : ∀ {x y}, otherEdge x y → edge (mirror x) (mirror y) := by
      intro x y h
      apply (mapsEdge (mirror x) (mirror y)).mpr
      simpa only [involutive] using h
    have backGoal : goal (mirror dest) := by
      apply (mapsGoal (mirror dest)).mpr
      simpa only [involutive] using atGoal
    refine ⟨mirror dest, backGoal, ?_⟩
    have backPath := transportPath mirror backEdge path
    simpa only [involutive] using backPath

/-- Given geometric compatibility and wall stock, path legality of a first
    wall plus failure of its reflected reply is equivalent to a cut witness. -/
theorem mirrorWallObstruction
    (mirror : Vertex → Vertex) (involutive : ∀ x, mirror (mirror x) = x)
    (openEdge wall reflectedWall : Vertex → Vertex → Prop)
    (symOpen : ∀ x y, openEdge x y ↔ openEdge (mirror x) (mirror y))
    (symWall : ∀ x y, reflectedWall x y ↔ wall (mirror x) (mirror y))
    (goal otherGoal : Vertex → Prop) (symGoal : ∀ x, goal x ↔ otherGoal (mirror x))
    (start : Vertex) :
    let afterFirst := Without openEdge wall
    let afterReply := Without openEdge (fun x y => wall x y ∨ reflectedWall x y)
    (CanReach afterFirst start goal ∧ CanReach afterFirst (mirror start) otherGoal ∧
        ¬ (CanReach afterReply start goal ∧ CanReach afterReply (mirror start) otherGoal))
    ↔
    (CanReach (Without openEdge wall) start goal ∧
        CanReach (Without openEdge reflectedWall) start goal ∧
        ∃ inside : Vertex → Prop, inside start ∧
          (∀ dest, inside dest → ¬ goal dest) ∧
          (∀ x y, inside x → ¬ inside y → openEdge x y → wall x y ∨ reflectedWall x y)) := by
  dsimp only
  have symWallBack (x y : Vertex) : wall x y ↔ reflectedWall (mirror x) (mirror y) := by
    have inverse := (symWall (mirror x) (mirror y)).symm
    simpa only [involutive] using inverse
  have firstEquiv : CanReach (Without openEdge reflectedWall) start goal ↔
      CanReach (Without openEdge wall) (mirror start) otherGoal := by
    apply canReach_mirror_iff mirror involutive _ _ goal otherGoal _ symGoal
    intro x y
    simp only [Without, symOpen x y, symWall x y]
  have jointEquiv : CanReach (Without openEdge (fun x y => wall x y ∨ reflectedWall x y)) start goal ↔
      CanReach (Without openEdge (fun x y => wall x y ∨ reflectedWall x y)) (mirror start) otherGoal := by
    apply canReach_mirror_iff mirror involutive _ _ goal otherGoal _ symGoal
    intro x y
    simp only [Without, symOpen x y, symWall x y, symWallBack x y, or_comm]
  have cut := jointCut_iff openEdge wall reflectedWall start goal
  constructor
  · rintro ⟨a, b, fail⟩
    refine ⟨a, firstEquiv.mpr b, cut.mp ?_⟩
    exact fun win => fail ⟨win, jointEquiv.mp win⟩
  · rintro ⟨a, b, certificate⟩
    exact ⟨a, firstEquiv.mp b, fun wins => cut.mpr certificate wins.1⟩

end Quoridor

#print axioms Quoridor.mirrorWallObstruction
