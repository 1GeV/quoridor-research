import StandardQuoridorArena

namespace Quoridor.Standard

open WallEnvelope (Cell Open boardGraph)

private theorem board_antitone {before after : Finset Wall} (subset : before ⊆ after) :
    BoardOf after ⊆ BoardOf before := by
  intro e openAfter wall member
  exact openAfter wall (subset member)

private theorem route_on_larger_board {before after : Finset Wall} (subset : before ⊆ after)
    {start : Cell} {row : Fin 9} (route : HasRoute after start row) :
    HasRoute before start row := by
  obtain ⟨endCell, goal, walk⟩ := route
  have subgraph : boardGraph (BoardOf after) ≤ boardGraph (BoardOf before) := by
    intro x y edgeAfter
    exact ⟨edgeAfter.1, board_antitone subset edgeAfter.2⟩
  exact ⟨endCell, goal, walk.mono subgraph⟩

private theorem swap_fits {layout : Finset Wall} {u v : Wall}
    (first : WallFits layout u) (second : WallFits (insert u layout) v) :
    WallFits layout v ∧ WallFits (insert v layout) u := by
  have different : v ≠ u := fun eq => second.1 (eq ▸ Finset.mem_insert_self u layout)
  refine ⟨⟨fun member => second.1 (Finset.mem_insert_of_mem member),
    fun w member => second.2 w (Finset.mem_insert_of_mem member)⟩, ?_⟩
  refine ⟨?_, ?_⟩
  · intro member
    rcases Finset.mem_insert.mp member with same | old
    · exact different same.symm
    · exact first.1 old
  · intro w member conflict
    rcases Finset.mem_insert.mp member with rfl | old
    · exact second.2 u (Finset.mem_insert_self u layout) (conflict_symm conflict)
    · exact first.2 w old conflict

/-- B may spend two walls on either side of A's ordinary step when the
specified edge remains open in the final layout and both final routes exist.
The original and swapped histories end at exactly the same full position. -/
theorem swap_walls_around_A_step
    (a a' b : Cell) (aStock bStock : Stock) (layout : Finset Wall) (u v : Wall)
    (aLive : a.2 ≠ 8) (nextLive : a'.2 ≠ 8) (bLive : b.2 ≠ 0)
    (separate : a' ≠ b) (reserve : 2 ≤ bStock.val)
    (first : WallFits layout u) (second : WallFits (insert u layout) v)
    (safeStep : Open (BoardOf (insert v (insert u layout))) a a')
    (routeA : HasRoute (insert v (insert u layout)) a' 8)
    (routeB : HasRoute (insert v (insert u layout)) b 0) :
    let root : Position := ⟨a, b, false, aStock, bStock, layout⟩
    let original1 := playWall root u
    let original2 := playPawn original1 a'
    let original3 := playWall original2 v
    let swapped1 := playWall root v
    let swapped2 := playPawn swapped1 a'
    let swapped3 := playWall swapped2 u
    (Move root original1 ∧ Move original1 original2 ∧ Move original2 original3) ∧
      (Move root swapped1 ∧ Move swapped1 swapped2 ∧ Move swapped2 swapped3) ∧
      original3 = swapped3 := by
  have oneOrder (w1 w2 : Wall) (fit1 : WallFits layout w1)
      (fit2 : WallFits (insert w1 layout) w2)
      (edgeOpen : Open (BoardOf (insert w2 (insert w1 layout))) a a')
      (aRoute : HasRoute (insert w2 (insert w1 layout)) a' 8)
      (bRoute : HasRoute (insert w2 (insert w1 layout)) b 0) :
      let root : Position := ⟨a, b, false, aStock, bStock, layout⟩
      let firstState := playWall root w1
      let secondState := playPawn firstState a'
      let thirdState := playWall secondState w2
      Move root firstState ∧ Move firstState secondState ∧ Move secondState thirdState := by
    have included : insert w1 layout ⊆ insert w2 (insert w1 layout) := by
      intro wall member
      exact Finset.mem_insert_of_mem member
    have open1 : Open (BoardOf (insert w1 layout)) a a' :=
      ⟨edgeOpen.1, board_antitone included edgeOpen.2⟩
    have openGraph : (boardGraph (BoardOf (insert w1 layout))).Adj a a' := open1
    have aPrior := static_route_after_pawn openGraph.reachable.symm
      (route_on_larger_board included aRoute)
    have bPrior := route_on_larger_board included bRoute
    have more : 0 < (spend bStock).val := by
      change 0 < bStock.val - 1
      omega
    have now : 0 < bStock.val := by omega
    refine ⟨⟨?_, Or.inr ⟨w1, now, fit1, aPrior, bPrior, rfl⟩⟩,
      ⟨?_, Or.inl ⟨a', Or.inl ⟨open1, separate⟩, rfl⟩⟩,
      ⟨?_, Or.inr ⟨w2, more, fit2, aRoute, bRoute, rfl⟩⟩⟩
    all_goals simp [playPawn, playWall, terminal, aLive, nextLive, bLive]
  have swapped := swap_fits first second
  have sameLayout : insert v (insert u layout) = insert u (insert v layout) :=
    Finset.insert_comm v u layout
  exact ⟨oneOrder u v first second safeStep routeA routeB,
    oneOrder v u swapped.1 swapped.2 (sameLayout ▸ safeStep)
      (sameLayout ▸ routeA) (sameLayout ▸ routeB), by
    simp [playWall, playPawn, sameLayout]⟩

#print axioms swap_walls_around_A_step

end Quoridor.Standard
