import StandardQuoridorArena

namespace Quoridor.Standard

open WallEnvelope (Cell Board Open edge PawnDest Relaxed Step Live boardGraph)

private theorem board_antitone {small large : Finset Wall} (included : small ⊆ large) :
    BoardOf large ⊆ BoardOf small := by
  intro e openLarge w inSmall
  exact openLarge w (included inSmall)

private theorem route_mono {small large : Finset Wall} (included : small ⊆ large)
    {p : Cell} {goal : Fin 9} (route : HasRoute large p goal) : HasRoute small p goal := by
  obtain ⟨target, row, path⟩ := route
  have monotone : boardGraph (BoardOf large) ≤ boardGraph (BoardOf small) := by
    intro x y step
    exact ⟨step.1, board_antitone included step.2⟩
  exact ⟨target, row, path.mono monotone⟩

def SuffixOpen (layout : Finset Wall) (a : Nat → Cell) (i n : Nat) : Prop :=
  ∀ j, i ≤ j → j < n → Open (BoardOf layout) (a j) (a (j + 1))

/-- The reference layout may omit earlier walls or an ordinary reply wall.
Each cutting placement is tested against both required static routes. -/
theorem legal_wall_preserves_suffix
    {reference actual : Finset Wall} {a : Nat → Cell} {i n : Nat} {b : Cell} {w : Wall}
    (included : reference ⊆ actual) (openPath : SuffixOpen actual a i n)
    (fits : WallFits actual w)
    (routeA : HasRoute (insert w actual) (a i) 8) (routeB : HasRoute (insert w actual) b 0)
    (cutRule : WallFits reference w →
      (∃ j, i ≤ j ∧ j < n ∧ edge (a j) (a (j + 1)) ∈ cuts w) →
      ¬ HasRoute (insert w reference) (a i) 8 ∨ ¬ HasRoute (insert w reference) b 0) :
    SuffixOpen (insert w actual) a i n := by
  intro j after before
  have old := openPath j after before
  refine ⟨old.1, ?_⟩
  intro slot installed
  rcases Finset.mem_insert.mp installed with rfl | preexisting
  · intro cutsStep
    have fitsReference : WallFits reference slot :=
      ⟨fun h => fits.1 (included h), fun x h => fits.2 x (included h)⟩
    have withSlot : insert slot reference ⊆ insert slot actual := by
      intro t ht
      rcases Finset.mem_insert.mp ht with rfl | ht
      · exact Finset.mem_insert_self _ _
      · exact Finset.mem_insert_of_mem (included ht)
    rcases cutRule fitsReference ⟨j, after, before, cutsStep⟩ with blocksA | blocksB
    · exact blocksA (route_mono withSlot routeA)
    · exact blocksB (route_mono withSlot routeB)
  · exact old.2 slot preexisting

structure PawnSuffixProof (reference : Finset Wall) (a : Nat → Cell) (n : Nat) where
  beforeB : Nat → Set Cell
  afterB : Nat → Set Cell
  finish : (a n).2 = 8
  liveA : ∀ i < n, (a i).2 ≠ 8
  liveB : ∀ i ≤ n, ∀ b ∈ beforeB i ∪ afterB i, b.2 ≠ 0
  avoidLanding : ∀ i < n, ∀ b ∈ afterB i, a (i + 1) ≠ b
  carry : ∀ i < n, afterB i ⊆ beforeB (i + 1)
  coverB : ∀ i < n, ∀ b ∈ beforeB i, ∀ q,
    Relaxed (BoardOf reference) ⟨b, a i, false⟩ ⟨a i, q, true⟩ → q ∈ afterB i
  cutRule : ∀ i < n, ∀ b ∈ beforeB i, ∀ w, WallFits reference w →
    (∃ j, i ≤ j ∧ j < n ∧ edge (a j) (a (j + 1)) ∈ cuts w) →
    ¬ HasRoute (insert w reference) (a i) 8 ∨ ¬ HasRoute (insert w reference) b 0

theorem PawnSuffixProof.sound {reference : Finset Wall} {a : Nat → Cell} {n : Nat}
    (proof : PawnSuffixProof reference a n) :
    ∀ (i : Nat) (s : LegalPosition), i ≤ n → s.val.a = a i →
      reference ⊆ s.val.walls → SuffixOpen s.val.walls a i n →
      s.val.b ∈ (if s.val.aToMove then proof.afterB i else proof.beforeB i) →
      Reaches arena .A (2 * (n - i) - if s.val.aToMove then 1 else 0) s := by
  have run (rank : Nat) : ∀ (i : Nat) (s : LegalPosition), i ≤ n → s.val.a = a i →
      reference ⊆ s.val.walls → SuffixOpen s.val.walls a i n →
      s.val.b ∈ (if s.val.aToMove then proof.afterB i else proof.beforeB i) →
      rank = 2 * (n - i) - (if s.val.aToMove then 1 else 0) →
      Reaches arena .A rank s := by
    induction rank using Nat.strongRecOn with
    | ind rank ih =>
      intro i s bound here referenceIn suffix possible rankEq
      have bLive : s.val.b.2 ≠ 0 := by
        apply proof.liveB i bound
        cases side : s.val.aToMove
        · exact Or.inl (by simpa [side] using possible)
        · exact Or.inr (by simpa [side] using possible)
      by_cases arrived : i = n
      · subst i
        have goal : arena.terminal s = some .A := by
          simp [arena, terminal, here, proof.finish]
        cases rank
        · exact goal
        · exact Or.inl goal
      have early : i < n := by omega
      have aLive : s.val.a.2 ≠ 8 := by simpa [here] using proof.liveA i early
      have live : arena.terminal s = none := by simp [arena, terminal, aLive, bLive]
      cases rank with
      | zero =>
        cases side : s.val.aToMove <;> simp [side] at rankEq <;> omega
      | succ k =>
        refine Or.inr ⟨live, ?_⟩
        cases side : s.val.aToMove
        · have moverB : arena.turn s ≠ .A := by simp [arena, mover, side]
          rw [if_neg moverB]
          refine ⟨standardArenaActive s live, ?_⟩
          intro t step
          have possBefore : s.val.b ∈ proof.beforeB i := by simpa [side] using possible
          have separate : s.val.b ≠ a i := fun h => s.property.1 (here.trans h.symm)
          have livePawn : Live ⟨s.val.b, a i, false⟩ := by
            exact ⟨separate, bLive, proof.liveA i early⟩
          have useIH (moved : t.val.aToMove = true) (sameA : t.val.a = a i)
              (stillRef : reference ⊆ t.val.walls) (stillOpen : SuffixOpen t.val.walls a i n)
              (seen : t.val.b ∈ proof.afterB i) : Reaches arena .A k t := by
            apply ih k (Nat.lt_succ_self k) i t bound sameA stillRef stillOpen
            · simpa [moved] using seen
            · simp [side] at rankEq
              simp [moved]
              omega
          change Move s.val t.val at step
          rcases step.2 with ⟨q, play, next⟩ | ⟨w, _, fits, routeA, routeB, next⟩
          · have old : PawnDest (BoardOf s.val.walls) ⟨s.val.b, a i, false⟩ q := by
              simpa [pawnState, side, here] using play
            have projected : Step True (BoardOf s.val.walls)
                ⟨s.val.b, a i, false⟩ (.pawn q) ⟨a i, q, true⟩ := ⟨livePawn, old, rfl⟩
            have seen := proof.coverB i early s.val.b possBefore q
              (WallEnvelope.step_relaxed (board_antitone referenceIn) projected)
            apply useIH <;> simp [next, playPawn, side, here, referenceIn, suffix, seen]
          · have projected : Step True (BoardOf s.val.walls)
                ⟨s.val.b, a i, false⟩ .stay ⟨a i, s.val.b, true⟩ := ⟨livePawn, trivial, rfl⟩
            have seen := proof.coverB i early s.val.b possBefore s.val.b
              (WallEnvelope.step_relaxed (board_antitone referenceIn) projected)
            have openAfter : SuffixOpen (insert w s.val.walls) a i n :=
              legal_wall_preserves_suffix referenceIn suffix fits
                (by simpa [here] using routeA) routeB (proof.cutRule i early s.val.b possBefore w)
            have withWall : reference ⊆ insert w s.val.walls :=
              fun _ mem => Finset.mem_insert_of_mem (referenceIn mem)
            apply useIH <;> simp [next, playWall, side, here, withWall, openAfter, seen]
        · have moverA : arena.turn s = .A := by simp [arena, mover, side]
          rw [if_pos moverA]
          have possAfter : s.val.b ∈ proof.afterB i := by simpa [side] using possible
          have next : PawnDest (BoardOf s.val.walls) (pawnState s.val) (a (i + 1)) := by
            apply Or.inl
            simpa [pawnState, side, here] using
              And.intro (suffix i le_rfl early) (proof.avoidLanding i early s.val.b possAfter)
          let t : LegalPosition :=
            ⟨playPawn s.val (a (i + 1)), pawn_moves_preserve_valid s.property live next⟩
          refine ⟨t, ⟨live, Or.inl ⟨a (i + 1), next, rfl⟩⟩, ?_⟩
          have tSide : t.val.aToMove = false := by simp [t, playPawn, side]
          apply ih k (Nat.lt_succ_self k) (i + 1) t (by omega)
          · simp [t, playPawn, side]
          · simpa [t, playPawn, side] using referenceIn
          · intro j start within
            simpa [t, playPawn, side] using suffix j (by omega) within
          · change t.val.b ∈ (if t.val.aToMove then proof.afterB (i + 1) else proof.beforeB (i + 1))
            rw [if_neg (by simp [tSide])]
            simpa [t, playPawn, side] using proof.carry i early possAfter
          · simp [side] at rankEq
            simp [tSide]
            omega
  intro i s within here referenceIn suffix phase
  exact run _ i s within here referenceIn suffix phase rfl

#print axioms legal_wall_preserves_suffix
#print axioms PawnSuffixProof.sound

end Quoridor.Standard
