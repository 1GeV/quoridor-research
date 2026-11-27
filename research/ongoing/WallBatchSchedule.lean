import StandardQuoridorArena
import Mathlib.Data.Finset.Range

namespace Quoridor.Standard

open WallEnvelope (Cell Edge Open Adj edge boardGraph)

def scheduledLayout (base : Finset Wall) (wall : Nat → Wall) (turns : Nat) : Finset Wall :=
  base ∪ (Finset.range turns).image wall

private theorem schedule_mono (base : Finset Wall) (wall : Nat → Wall)
    {i j : Nat} (ordered : i ≤ j) :
    scheduledLayout base wall i ⊆ scheduledLayout base wall j := by
  classical
  intro w member
  rcases Finset.mem_union.mp member with old | placed
  · exact Finset.mem_union_left _ old
  · obtain ⟨k, early, rfl⟩ := Finset.mem_image.mp placed
    exact Finset.mem_union_right _ (Finset.mem_image.mpr ⟨k,
      Finset.mem_range.mpr (lt_of_lt_of_le (Finset.mem_range.mp early) ordered), rfl⟩)

private theorem graph_antitone {before after : Finset Wall} (subset : before ⊆ after) :
    boardGraph (BoardOf after) ≤ boardGraph (BoardOf before) := by
  intro x y adjacent
  exact ⟨adjacent.1, fun w isIn => adjacent.2 w (subset isIn)⟩

private theorem route_mono {before after : Finset Wall} (subset : before ⊆ after)
    {p : Cell} {goal : Fin 9} (route : HasRoute after p goal) : HasRoute before p goal := by
  obtain ⟨target, row, path⟩ := route
  exact ⟨target, row, path.mono (graph_antitone subset)⟩

/-- Compatibility and both goal routes on a larger layout certify a real wall
move in any smaller layout with the given pawns, a live turn and wall stock. -/
theorem wall_move_of_layout_subset {s : Position} {envelope : Finset Wall} {w : Wall}
    (subset : s.walls ⊆ envelope) (live : terminal s = none)
    (stock : 0 < (moverStock s).val) (fits : WallFits envelope w)
    (aRoute : HasRoute (insert w envelope) s.a 8)
    (bRoute : HasRoute (insert w envelope) s.b 0) : Move s (playWall s w) := by
  have inserted : insert w s.walls ⊆ insert w envelope := by
    intro x mem
    rcases Finset.mem_insert.mp mem with rfl | old
    · exact Finset.mem_insert_self _ _
    · exact Finset.mem_insert_of_mem (subset old)
  have fitsActual : WallFits s.walls w :=
    ⟨fun mem => fits.1 (subset mem), fun other mem => fits.2 other (subset mem)⟩
  exact ⟨live, Or.inr ⟨w, stock, fitsActual, route_mono inserted aRoute,
    route_mono inserted bRoute, rfl⟩⟩

/-- A wall that cuts any required future edge cannot already be on the board
if each edge is still open. Preserve every wall in the defender envelope and
filter the final attacker placements by this condition. -/
theorem wall_move_of_suffix_envelope {s : Position} {defenders attackers : Finset Wall}
    {required : Finset Edge} {w : Wall}
    (included : s.walls ⊆ defenders ∪ attackers)
    (futureOpen : ∀ e ∈ required, e ∈ BoardOf s.walls)
    (live : terminal s = none) (stock : 0 < (moverStock s).val)
    (fits : WallFits (defenders ∪ attackers.filter (fun x => Disjoint (cuts x) required)) w)
    (aRoute : HasRoute (insert w (defenders ∪ attackers.filter
      (fun x => Disjoint (cuts x) required))) s.a 8)
    (bRoute : HasRoute (insert w (defenders ∪ attackers.filter
      (fun x => Disjoint (cuts x) required))) s.b 0) : Move s (playWall s w) := by
  apply wall_move_of_layout_subset ?_ live stock fits aRoute bRoute
  intro x actual
  rcases Finset.mem_union.mp (included actual) with known | candidate
  · exact Finset.mem_union_left _ known
  · refine Finset.mem_union_right _ (Finset.mem_filter.mpr ⟨candidate, ?_⟩)
    exact Finset.disjoint_left.mpr fun e cut demanded => futureOpen e demanded x actual cut

#print axioms wall_move_of_suffix_envelope

private theorem reachable_segment (G : SimpleGraph Cell) (a : Nat → Cell) (start count : Nat)
    (adjacent : ∀ j, start ≤ j → j < start + count → G.Adj (a j) (a (j + 1))) :
    G.Reachable (a start) (a (start + count)) := by
  induction count with
  | zero => simp
  | succ n ih =>
    have prior := ih (fun j lo hi => adjacent j lo (by omega))
    exact prior.trans (adjacent (start + n) (by omega) (by omega)).reachable

/-- Wall i is placed immediately before ordinary pawn step i.
The schedule permits an edge exactly when the initial layout permits it
and none of the walls already played cuts it. -/
theorem scheduled_steps_iff (base : Finset Wall) (wall : Nat → Wall) (a : Nat → Cell) (n : Nat) :
    (∀ j < n, Open (BoardOf (scheduledLayout base wall (j + 1))) (a j) (a (j + 1))) ↔
    ((∀ j < n, Open (BoardOf base) (a j) (a (j + 1))) ∧
      ∀ i j, i ≤ j → j < n → edge (a j) (a (j + 1)) ∉ cuts (wall i)) := by
  classical
  constructor
  · intro step
    refine ⟨fun j hj => ⟨(step j hj).1, fun w h => (step j hj).2 w
      (Finset.mem_union_left _ h)⟩, ?_⟩
    intro i j order hj
    exact (step j hj).2 (wall i) (Finset.mem_union_right _
      (Finset.mem_image.mpr ⟨i, Finset.mem_range.mpr (by omega), rfl⟩))
  · rintro ⟨initial, noCut⟩ j hj
    refine ⟨(initial j hj).1, ?_⟩
    intro w member
    rcases Finset.mem_union.mp member with old | placed
    · exact (initial j hj).2 w old
    · obtain ⟨i, before, rfl⟩ := Finset.mem_image.mp placed
      have within := Finset.mem_range.mp before
      exact noCut i j (by omega) hj

/-- If the pawn steps are compatible with their scheduled closures, the
route-preservation test need only run at the end of a wall-only opponent
segment. Each pre-step pawn can follow the remaining fragment to the
final pawn's route. The opponent's pawn is stationary. -/
theorem scheduled_routes_from_final
    (base : Finset Wall) (wall : Nat → Wall) (a : Nat → Cell) (b : Cell) (n : Nat)
    (steps : ∀ j < n, Open (BoardOf (scheduledLayout base wall (j + 1))) (a j) (a (j + 1)))
    (endA : HasRoute (scheduledLayout base wall n) (a n) 8)
    (endB : HasRoute (scheduledLayout base wall n) b 0) :
    ∀ i < n, HasRoute (scheduledLayout base wall (i + 1)) (a i) 8 ∧
      HasRoute (scheduledLayout base wall (i + 1)) b 0 := by
  intro i hi
  have between := schedule_mono base wall (show i + 1 ≤ n by omega)
  have endHere := route_mono between endA
  have segment := reachable_segment (boardGraph (BoardOf (scheduledLayout base wall (i + 1))))
    a i (n - i) fun j lo hi' =>
      graph_antitone (schedule_mono base wall (show i + 1 ≤ j + 1 by omega))
        (steps j (by omega))
  rw [Nat.add_sub_of_le (show i ≤ n by omega)] at segment
  exact ⟨static_route_after_pawn segment.symm endHere, route_mono between endB⟩

#print axioms scheduled_steps_iff
#print axioms scheduled_routes_from_final

/-- The B-turn state before step i in a segment of successive B walls. -/
def beforeScheduledWall (base : Finset Wall) (wall : Nat → Wall) (a : Nat → Cell)
    (b : Cell) (aStock bStock : Stock) (i : Nat) : Position :=
  ⟨a i, b, false, aStock, ⟨bStock.val - i, by have := bStock.isLt; omega⟩,
    scheduledLayout base wall i⟩

private theorem schedule_insert (base : Finset Wall) (wall : Nat → Wall) (i : Nat) :
    scheduledLayout base wall (i + 1) = insert (wall i) (scheduledLayout base wall i) := by
  classical
  ext w
  simp only [scheduledLayout, Finset.mem_insert, Finset.mem_union, Finset.mem_image,
    Finset.mem_range]
  constructor
  · rintro (baseMember | ⟨j, bound, rfl⟩)
    · exact Or.inr (Or.inl baseMember)
    · by_cases same : j = i
      · exact Or.inl (congrArg wall same)
      · exact Or.inr (Or.inr ⟨j, by omega, rfl⟩)
  · rintro (rfl | baseMember | ⟨j, bound, rfl⟩)
    · exact Or.inr ⟨i, by omega, rfl⟩
    · exact Or.inl baseMember
    · exact Or.inr ⟨j, by omega, rfl⟩

/-- For the full move rules, an admissible wall schedule has to pass
geometric compatibility, edge deadlines, and the two final route checks.
No earlier route search is needed. -/
theorem scheduled_moves_from_final
    (base : Finset Wall) (wall : Nat → Wall) (a : Nat → Cell) (b : Cell)
    (aStock bStock : Stock) (n : Nat) (reserve : n ≤ bStock.val)
    (fits : ∀ i < n, WallFits (scheduledLayout base wall i) (wall i))
    (alive : ∀ i < n, (a i).2 ≠ 8) (bAlive : b.2 ≠ 0)
    (separate : ∀ i < n, a (i + 1) ≠ b)
    (openInitially : ∀ j < n, Open (BoardOf base) (a j) (a (j + 1)))
    (noCut : ∀ i j, i ≤ j → j < n → edge (a j) (a (j + 1)) ∉ cuts (wall i))
    (endA : HasRoute (scheduledLayout base wall n) (a n) 8)
    (endB : HasRoute (scheduledLayout base wall n) b 0) :
    ∀ i < n,
      let before := beforeScheduledWall base wall a b aStock bStock i
      let between := playWall before (wall i)
      Move before between ∧ Move between (beforeScheduledWall base wall a b aStock bStock (i + 1)) := by
  have steps := (scheduled_steps_iff base wall a n).2 ⟨openInitially, noCut⟩
  intro i hi
  have ⟨aRoute, bRoute⟩ := scheduled_routes_from_final base wall a b n steps endA endB i hi
  rw [schedule_insert base wall i] at aRoute bRoute
  have step := steps i hi
  rw [schedule_insert base wall i] at step
  have openTurn : ∀ stocks, terminal
      ⟨a i, b, false, aStock, stocks, scheduledLayout base wall i⟩ = none := by
    intro _
    simp [terminal, alive i hi, bAlive]
  have stockEq : spend (⟨bStock.val - i, by have := bStock.isLt; omega⟩ : Stock) =
      ⟨bStock.val - (i + 1), by have := bStock.isLt; omega⟩ := by
    apply Fin.ext
    simp only [spend]
    omega
  refine ⟨⟨openTurn _, Or.inr ⟨wall i, ?_, fits i hi, aRoute, bRoute, rfl⟩⟩,
    ⟨?_, Or.inl ⟨a (i + 1), Or.inl ⟨step, separate i hi⟩, ?_⟩⟩⟩
  · change 0 < bStock.val - i
    omega
  · simp [beforeScheduledWall, playWall, terminal, alive i hi, bAlive]
  · simp [beforeScheduledWall, playPawn, playWall, stockEq, schedule_insert]

#print axioms scheduled_moves_from_final

end Quoridor.Standard
