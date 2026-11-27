import StandardQuoridorArena
import Mathlib.Data.Finset.Card

namespace Quoridor

open Finset

variable {State Phase : Type} [Fintype State]

noncomputable def livePhase (game : Arena State) (phase : State → Phase)
    (key : Phase) : Finset State := by
  classical
  exact univ.filter fun s => game.terminal s = none ∧ phase s = key

theorem mem_livePhase (game : Arena State) (phase : State → Phase)
    (key : Phase) (s : State) :
    s ∈ livePhase game phase key ↔ game.terminal s = none ∧ phase s = key := by
  classical
  simp [livePhase]

/-- In a fixed phase, compress a winning rank by counting the live states
at or below it. A phase change spends fuel. -/
theorem reaches_by_phase_horizon (game : Arena State) (winner : Player)
    (cert : WinCertificate game winner) (phase : State → Phase) (fuel : State → Nat)
    (cap : Nat) (phaseBound : ∀ key, (livePhase game phase key).card ≤ cap)
    (stepPhase : ∀ s t, game.step s t →
      fuel t < fuel s ∨ (fuel t = fuel s ∧ phase t = phase s))
    (start : State) (starts : cert.domain start) :
    Reaches game winner ((fuel start + 1) * cap) start := by
  classical
  let below (s : State) := (livePhase game phase (phase s)).filter
    (fun t => cert.rank t ≤ cert.rank s)
  let credit (s : State) := if game.terminal s = none then (below s).card else 0
  let rank (s : State) := fuel s * cap + credit s
  have creditBound (s : State) : credit s ≤ cap := by
    by_cases live : game.terminal s = none
    · simp only [credit, if_pos live]
      exact le_trans (card_le_card (filter_subset _ _)) (phaseBound _)
    · simp [credit, live]
  have selfMem {s : State} (live : game.terminal s = none) : s ∈ below s := by
    simp [below, livePhase, live]
  have positive {s : State} (live : game.terminal s = none) : 0 < credit s := by
    simp only [credit, if_pos live]
    exact card_pos.mpr ⟨s, selfMem live⟩
  have rankDrop {s t : State} (live : game.terminal s = none) (step : game.step s t)
      (decreased : cert.rank t < cert.rank s) : rank t < rank s := by
    rcases stepPhase s t step with spent | ⟨sameFuel, samePhase⟩
    · calc
        rank t ≤ fuel t * cap + cap := Nat.add_le_add_left (creditBound _) _
        _ = (fuel t + 1) * cap := by rw [Nat.add_mul, Nat.one_mul]
        _ ≤ fuel s * cap := Nat.mul_le_mul_right _ (by omega)
        _ < rank s := Nat.lt_add_of_pos_right (positive live)
    · have lessCredit : credit t < credit s := by
        by_cases liveT : game.terminal t = none
        · simp only [credit, if_pos liveT, if_pos live]
          apply card_lt_card
          have sub : below t ⊆ below s := by
            intro x xMem
            have info := mem_filter.mp xMem
            exact mem_filter.mpr ⟨by simpa only [samePhase] using info.1,
              le_trans info.2 (Nat.le_of_lt decreased)⟩
          refine Finset.ssubset_iff_subset_ne.mpr ⟨sub, ?_⟩
          intro equal
          have present : s ∈ below t := equal.symm ▸ selfMem live
          exact (Nat.not_le_of_lt decreased) (mem_filter.mp present).2
        · simpa only [credit, if_neg liveT, if_pos live] using positive live
      simp only [rank, sameFuel]
      exact Nat.add_lt_add_left lessCredit _
  let compressed : WinCertificate game winner :=
    { domain := cert.domain
      rank := rank
      terminalRank := fun s mem notGoal =>
        lt_of_lt_of_le (positive (cert.safeTerminal s mem notGoal)) (Nat.le_add_left _ _)
      safeTerminal := cert.safeTerminal
      active := cert.active
      choose := fun s mem live own => by
        obtain ⟨t, move, child, lower⟩ := cert.choose s mem live own
        exact ⟨t, move, child, rankDrop live move lower⟩
      cover := fun s t mem live own move => by
        obtain ⟨child, lower⟩ := cert.cover s t mem live own move
        exact ⟨child, rankDrop live move lower⟩ }
  refine reaches_mono game winner ?_ start (winCertificate_sound compressed start starts)
  change fuel start * cap + credit start ≤ (fuel start + 1) * cap
  rw [Nat.add_mul, Nat.one_mul]
  exact Nat.add_le_add_left (creditBound start) _

#print axioms reaches_by_phase_horizon

end Quoridor

namespace Quoridor.Standard

open WallEnvelope (Cell)

private def phase (s : LegalPosition) : Finset Wall × Stock × Stock :=
  (s.val.walls, s.val.aStock, s.val.bStock)

private def remaining (s : LegalPosition) : Nat :=
  s.val.aStock.val + s.val.bStock.val

private def ordinal (square : Cell) : Nat := 9 * square.2.val + square.1.val

private theorem ordinal_injective : Function.Injective ordinal := by
  intro p q eq
  have pFile := p.1.isLt
  have qFile := q.1.isLt
  unfold ordinal at eq
  exact Prod.ext (Fin.ext (by omega)) (Fin.ext (by omega))

-- A occupies one of the first 72 cells. B occupies one of the last 72.
-- The 9 lowest A cells admit all 72 B cells. The other 63 exclude A's cell.
private def pairNumber (a b : Nat) : Nat :=
  if a < 9 then 72 * a + (b - 9)
  else 648 + 71 * (a - 9) + (if a < b then b - 10 else b - 9)

private theorem pairNumber_bound {a b : Nat} (ha : a < 72) (lo : 9 ≤ b)
    (hi : b < 81) : pairNumber a b < 5121 := by
  unfold pairNumber
  split <;> (try split) <;> omega

private theorem pairNumber_inj {a b c d : Nat} (ha : a < 72) (hb : 9 ≤ b ∧ b < 81)
    (hc : c < 72) (hd : 9 ≤ d ∧ d < 81) (ab : a ≠ b) (cd : c ≠ d)
    (same : pairNumber a b = pairNumber c d) : a = c ∧ b = d := by
  unfold pairNumber at same
  by_cases al : a < 9 <;> by_cases cl : c < 9 <;>
    by_cases ae : a < b <;> by_cases ce : c < d <;>
    simp only [al, cl, ae, ce, if_true, if_false] at same <;> omega

private theorem liveOrdinals (s : LegalPosition) (live : terminal s.val = none) :
    ordinal s.val.a < 72 ∧ (9 ≤ ordinal s.val.b ∧ ordinal s.val.b < 81) ∧
      ordinal s.val.a ≠ ordinal s.val.b := by
  have ⟨a, b⟩ := not_goal_if_live live
  have af := s.val.a.1.isLt
  have bf := s.val.b.1.isLt
  have ar := s.val.a.2.isLt
  have br := s.val.b.2.isLt
  have ra : s.val.a.2.val ≠ 8 := fun h => a (Fin.ext h)
  have rb : s.val.b.2.val ≠ 0 := fun h => b (Fin.ext h)
  refine ⟨by unfold ordinal; omega, ⟨by unfold ordinal; omega, by unfold ordinal; omega⟩, ?_⟩
  exact fun eq => s.property.1 (ordinal_injective eq)

private def pawnCode (s : LegalPosition) : Fin 5121 × Bool :=
  (⟨min (pairNumber (ordinal s.val.a) (ordinal s.val.b)) 5120,
    lt_of_le_of_lt (Nat.min_le_right _ _) (by decide)⟩, s.val.aToMove)

private theorem pawnCode_value (s : LegalPosition) (live : terminal s.val = none) :
    (pawnCode s).1.val = pairNumber (ordinal s.val.a) (ordinal s.val.b) := by
  have ⟨ha, ⟨lo, hi⟩, _⟩ := liveOrdinals s live
  exact Nat.min_eq_left (Nat.le_of_lt_succ (pairNumber_bound ha lo hi))

private theorem card_le_type_of_injOn {α β : Type} [Fintype β] (source : Finset α)
    (encode : α → β) (injective : Set.InjOn encode (source : Set α)) :
    source.card ≤ Fintype.card β := by
  rw [← Finset.card_univ]
  exact Finset.card_le_card_of_injOn encode (fun x _ => Finset.mem_univ (encode x)) injective

private theorem phaseCard (key : Finset Wall × Stock × Stock) :
    (livePhase arena phase key).card ≤ 10242 := by
  change (livePhase arena phase key).card ≤ 5121 * 2
  rw [← Fintype.card_fin 5121, ← Fintype.card_bool, ← Fintype.card_prod]
  apply card_le_type_of_injOn _ pawnCode
  · intro s hs t ht codes
    have ⟨sl, ps⟩ := (mem_livePhase arena phase key s).mp hs
    have ⟨tl, pt⟩ := (mem_livePhase arena phase key t).mp ht
    have sl' : terminal s.val = none := sl
    have tl' : terminal t.val = none := tl
    have numbers := congrArg (fun code : Fin 5121 × Bool => code.1.val) codes
    rw [pawnCode_value s sl', pawnCode_value t tl'] at numbers
    have ⟨sa, sb, ab⟩ := liveOrdinals s sl'
    have ⟨ta, tb, cd⟩ := liveOrdinals t tl'
    have ⟨sameA, sameB⟩ := pairNumber_inj sa sb ta tb ab cd numbers
    have pa := ordinal_injective sameA
    have pb := ordinal_injective sameB
    have turns : s.val.aToMove = t.val.aToMove := congrArg Prod.snd codes
    have same := ps.trans pt.symm
    apply Subtype.ext
    rcases s with ⟨⟨a, b, turn, as, bs, walls⟩, _⟩
    rcases t with ⟨⟨c, d, time, cs, ds, layout⟩, _⟩
    simp only [phase, Prod.mk.injEq] at same
    change a = c at pa
    change b = d at pb
    change turn = time at turns
    subst c d time
    obtain ⟨rfl, rfl, rfl⟩ := same
    rfl

private theorem stepPhase (s t : LegalPosition) (step : arena.step s t) :
    remaining t < remaining s ∨ (remaining t = remaining s ∧ phase t = phase s) := by
  change Move s.val t.val at step
  rcases step.2 with ⟨target, _, moved⟩ | ⟨wall, stock, _, _, _, moved⟩
  · right
    cases turn : s.val.aToMove <;> simp [remaining, phase, moved, playPawn, turn]
  · left
    cases turn : s.val.aToMove
    · simp [moverStock, turn] at stock
      simp only [remaining, moved, playWall, turn, Bool.false_eq_true, if_false, spend]
      omega
    · simp [moverStock, turn] at stock
      simp only [remaining, moved, playWall, turn, if_true, spend]
      omega

/-- A forced win from the standard opening has a uniform half-turn
deadline determined by the number of possible wall phases on a play. -/
theorem opening_win_within_phase_bound (winner : Player)
    (win : FiniteWin arena winner root) : Reaches arena winner 215082 root := by
  let cert := minimalWinCertificate arena winner standardArenaActive
  have within :=
    reaches_by_phase_horizon arena winner cert phase remaining 10242 phaseCard stepPhase root win
  simpa [remaining, root, rootPosition] using within

#print axioms opening_win_within_phase_bound

end Quoridor.Standard
