import StandardQuoridorArena

namespace Quoridor.Standard

def SameGeometry (old stronger : Position) : Prop :=
  old.a = stronger.a ∧ old.b = stronger.b ∧
  old.aToMove = stronger.aToMove ∧ old.walls = stronger.walls

def opponent : Player → Player
  | .A => .B
  | .B => .A

def stockOf (s : Position) : Player → Nat
  | .A => s.aStock.val
  | .B => s.bStock.val

/-- The stronger state offers the contender more walls and the opponent fewer. -/
def BetterFor (contender : Player) (old stronger : Position) : Prop :=
  SameGeometry old stronger ∧
  stockOf old contender ≤ stockOf stronger contender ∧
  stockOf stronger (opponent contender) ≤ stockOf old (opponent contender)

theorem BetterFor.swap {contender : Player} {old stronger : Position}
    (h : BetterFor contender old stronger) :
    BetterFor (opponent contender) stronger old := by
  obtain ⟨⟨ha, hb, turn, layout⟩, own, opp⟩ := h
  cases contender <;>
    exact ⟨⟨ha.symm, hb.symm, turn.symm, layout.symm⟩, opp, own⟩

theorem BetterFor.sameTurn {contender : Player} {old stronger : Position}
    (h : BetterFor contender old stronger) : mover old = mover stronger := by
  unfold mover
  rw [h.1.2.2.1]

theorem BetterFor.sameTerminal {contender : Player} {old stronger : Position}
    (h : BetterFor contender old stronger) : terminal old = terminal stronger := by
  unfold terminal
  rw [h.1.1, h.1.2.1]

theorem BetterFor.pawn {contender : Player} {old stronger : Position}
    (h : BetterFor contender old stronger) (dest : WallEnvelope.Cell) :
    BetterFor contender (playPawn old dest) (playPawn stronger dest) := by
  obtain ⟨⟨ha, hb, turn, layout⟩, own, opp⟩ := h
  cases origin : old.aToMove
  all_goals
    have copy : stronger.aToMove = old.aToMove := turn.symm
    rw [origin] at copy
    cases contender <;>
      simp [BetterFor, SameGeometry, playPawn, stockOf, opponent, origin, copy, ha, hb,
        layout, stockOf] at * <;> omega

theorem BetterFor.wall {contender : Player} {old stronger : Position}
    (h : BetterFor contender old stronger) (wall : Wall) :
    BetterFor contender (playWall old wall) (playWall stronger wall) := by
  obtain ⟨⟨ha, hb, turn, layout⟩, own, opp⟩ := h
  cases origin : old.aToMove
  all_goals
    have copy : stronger.aToMove = old.aToMove := turn.symm
    rw [origin] at copy
    cases contender <;>
      simp [BetterFor, SameGeometry, playWall, stockOf, opponent, spend, origin, copy, ha, hb,
        layout, stockOf] at * <;> omega

theorem stockOfMover (s : Position) : stockOf s (mover s) = (moverStock s).val := by
  cases turn : s.aToMove <;> simp [stockOf, mover, moverStock, turn]

theorem copyOwnMove {contender : Player} {old stronger next : Position}
    (h : BetterFor contender old stronger) (turn : mover old = contender)
    (step : Move old next) :
    ∃ after, Move stronger after ∧ BetterFor contender next after := by
  have ⟨ha, hb, side, layout⟩ := h.1
  obtain ⟨live, pawn | wall⟩ := step
  · obtain ⟨dest, path, rfl⟩ := pawn
    refine ⟨playPawn stronger dest, ⟨h.sameTerminal ▸ live, Or.inl ⟨dest, ?_, rfl⟩⟩, h.pawn dest⟩
    simpa [pawnState, side, ha, hb, layout] using path
  · obtain ⟨slot, inStock, fits, aRoute, bRoute, rfl⟩ := wall
    have enough := h.2.1
    rw [← turn, stockOfMover, h.sameTurn] at enough
    rw [stockOfMover] at enough
    refine ⟨playWall stronger slot, ⟨h.sameTerminal ▸ live, Or.inr
      ⟨slot, by omega, ?_, ?_, ?_, rfl⟩⟩, h.wall slot⟩
    · simpa [layout] using fits
    · simpa [layout, ha] using aRoute
    · simpa [layout, hb] using bRoute

theorem copyOpponentMove {contender : Player} {old stronger after : Position}
    (h : BetterFor contender old stronger) (turn : mover old ≠ contender)
    (step : Move stronger after) :
    ∃ next, Move old next ∧ BetterFor contender next after := by
  have own : mover stronger = opponent contender := by
    have same := h.sameTurn
    cases contender <;> cases origin : mover old <;>
      simp [origin, opponent] at same turn ⊢ <;> exact same.symm
  obtain ⟨next, verified, comparison⟩ := copyOwnMove h.swap own step
  have result := comparison.swap
  cases contender <;> exact ⟨next, verified, result⟩

theorem reaches_under_stock_advantage (contender : Player) (limit : Nat) :
    ∀ old stronger : LegalPosition, BetterFor contender old.val stronger.val →
      Reaches arena contender limit old → Reaches arena contender limit stronger := by
  induction limit with
  | zero =>
    intro old stronger advantage oldWins
    have endEq : arena.terminal old = arena.terminal stronger := advantage.sameTerminal
    change arena.terminal old = some contender at oldWins
    change arena.terminal stronger = some contender
    exact endEq ▸ oldWins
  | succ limit ih =>
    intro old stronger advantage oldWins
    have endEq : arena.terminal old = arena.terminal stronger := advantage.sameTerminal
    rcases oldWins with finished | ⟨live, continuations⟩
    · exact Or.inl (endEq ▸ finished)
    · have active : arena.terminal stronger = none := endEq ▸ live
      refine Or.inr ⟨active, ?_⟩
      have turnEq : arena.turn old = arena.turn stronger := advantage.sameTurn
      by_cases owner : arena.turn old = contender
      · rw [if_pos owner] at continuations
        rw [if_pos (turnEq ▸ owner)]
        obtain ⟨next, legal, wins⟩ := continuations
        obtain ⟨after, step, comparison⟩ := copyOwnMove advantage owner legal
        have legalAfter : Valid after := by
          obtain ⟨ha, hb, _, layout⟩ := comparison.1
          simpa [Valid, ha, hb, layout] using next.property
        exact ⟨⟨after, legalAfter⟩, step, ih next ⟨after, legalAfter⟩ comparison wins⟩
      · rw [if_neg owner] at continuations
        rw [if_neg (turnEq ▸ owner)]
        refine ⟨standardArenaActive stronger active, ?_⟩
        intro after legal
        obtain ⟨next, step, comparison⟩ := copyOpponentMove advantage owner legal
        have legalNext : Valid next := by
          obtain ⟨ha, hb, _, layout⟩ := comparison.1
          simpa [Valid, ← ha, ← hb, ← layout] using after.property
        exact ih ⟨next, legalNext⟩ after comparison (continuations.2 ⟨next, legalNext⟩ step)

theorem finiteWin_under_stock_advantage {contender : Player} {old stronger : LegalPosition}
    (advantage : BetterFor contender old.val stronger.val) (wins : FiniteWin arena contender old) :
    FiniteWin arena contender stronger := by
  obtain ⟨limit, proof⟩ := wins
  exact ⟨limit, reaches_under_stock_advantage contender limit old stronger advantage proof⟩

#print axioms reaches_under_stock_advantage
#print axioms finiteWin_under_stock_advantage

end Quoridor.Standard
