import Lean
import Mathlib.Data.Finset.Lattice.Fold
import Mathlib.Data.Fintype.Basic
import Mathlib.Data.Nat.Find

namespace Quoridor

inductive Player where
  | A
  | B
  deriving DecidableEq

structure Arena (State : Type) where
  turn : State → Player
  terminal : State → Option Player
  step : State → State → Prop

variable {State : Type}

def Reaches (game : Arena State) (winner : Player) : Nat → State → Prop
  | 0, s => game.terminal s = some winner
  | n + 1, s =>
    game.terminal s = some winner ∨
    (game.terminal s = none ∧
      if game.turn s = winner then
        ∃ t, game.step s t ∧ Reaches game winner n t
      else
        (∃ t, game.step s t) ∧
        ∀ t, game.step s t → Reaches game winner n t)

structure WinCertificate (game : Arena State) (winner : Player) where
  domain : State → Prop
  rank : State → Nat
  terminalRank : ∀ s, domain s → game.terminal s ≠ some winner → 0 < rank s
  safeTerminal : ∀ s, domain s → game.terminal s ≠ some winner → game.terminal s = none
  active : ∀ s, domain s → game.terminal s = none →
    ∃ t, game.step s t
  choose : ∀ s, domain s → game.terminal s = none → game.turn s = winner →
    ∃ t, game.step s t ∧ domain t ∧ rank t < rank s
  cover : ∀ s t, domain s → game.terminal s = none → game.turn s ≠ winner →
    game.step s t → domain t ∧ rank t < rank s

theorem reaches_mono (game : Arena State) (winner : Player)
    {n m : Nat} (le : n ≤ m) (s : State) :
    Reaches game winner n s → Reaches game winner m s := by
  induction m generalizing n s with
  | zero =>
    have : n = 0 := by omega
    subst n
    exact id
  | succ m ih =>
    cases n with
    | zero =>
      intro win
      exact Or.inl win
    | succ n =>
      intro win
      rcases win with finished | ⟨live, rest⟩
      · exact Or.inl finished
      · exact Or.inr ⟨live, by
          by_cases owns : game.turn s = winner
          · simp only [if_pos owns] at rest ⊢
            obtain ⟨t, step, wins⟩ := rest
            exact ⟨t, step, ih (by omega) t wins⟩
          · simp only [if_neg owns] at rest ⊢
            exact ⟨rest.1, fun t step => ih (by omega) t (rest.2 t step)⟩⟩

theorem winCertificate_sound {game : Arena State} {winner : Player}
    (cert : WinCertificate game winner) (s : State) (member : cert.domain s) :
    Reaches game winner (cert.rank s) s := by
  have helper (n : Nat) : ∀ t, cert.domain t → cert.rank t = n → Reaches game winner n t := by
    induction n using Nat.strongRecOn with
    | ind n ih =>
      intro t member equalRank
      classical
      by_cases won : game.terminal t = some winner
      · cases n with
        | zero => exact won
        | succ n => exact Or.inl won
      · have positive := cert.terminalRank t member won
        have live := cert.safeTerminal t member won
        cases n with
        | zero => omega
        | succ n =>
          apply Or.inr
          refine ⟨live, ?_⟩
          by_cases owns : game.turn t = winner
          · rw [if_pos owns]
            obtain ⟨u, step, mem, drop⟩ := cert.choose t member live owns
            exact ⟨u, step, reaches_mono game winner (by omega) u
              (ih (cert.rank u) (by omega) u mem rfl)⟩
          · rw [if_neg owns]
            refine ⟨cert.active t member live, ?_⟩
            intro u step
            obtain ⟨mem, drop⟩ := cert.cover t u member live owns step
            exact reaches_mono game winner (by omega) u
              (ih (cert.rank u) (by omega) u mem rfl)
  exact helper _ s member rfl

structure SafetyCertificate (game : Arena State) (threat : Player) where
  domain : State → Prop
  safe : ∀ s, domain s → game.terminal s ≠ some threat
  allThreat : ∀ s t, domain s → game.terminal s = none → game.turn s = threat →
    game.step s t → domain t
  someReply : ∀ s, domain s → game.terminal s = none → game.turn s ≠ threat →
    ∃ t, game.step s t ∧ domain t

theorem safetyCertificate_sound {game : Arena State} {threat : Player}
    (cert : SafetyCertificate game threat) (s : State) (member : cert.domain s) :
    ∀ n, ¬Reaches game threat n s := by
  intro n
  induction n generalizing s with
  | zero => exact cert.safe s member
  | succ n ih =>
    rintro (won | ⟨live, rest⟩)
    · exact cert.safe s member won
    by_cases owns : game.turn s = threat
    · simp only [if_pos owns] at rest
      obtain ⟨t, step, force⟩ := rest
      exact ih t (cert.allThreat s t member live owns step) force
    · simp only [if_neg owns] at rest
      obtain ⟨t, step, mem⟩ := cert.someReply s member live owns
      exact ih t mem (rest.2 t step)

def FiniteWin (game : Arena State) (winner : Player) (s : State) : Prop :=
  ∃ n, Reaches game winner n s

theorem twoSafetyCertificates {game : Arena State}
    (forA : SafetyCertificate game .B) (forB : SafetyCertificate game .A)
    (s : State) (memberA : forA.domain s) (memberB : forB.domain s) :
    ¬FiniteWin game .A s ∧ ¬FiniteWin game .B s :=
  ⟨fun ⟨n, wins⟩ => safetyCertificate_sound forB s memberB n wins,
   fun ⟨n, wins⟩ => safetyCertificate_sound forA s memberA n wins⟩

/-- The complement of the winning attractor is a safety domain in a finite
    arena. At defender turns, take a common bound over the finitely many
    successors if all of them are winning for the threat. -/
noncomputable def safetyComplement [Fintype State] (game : Arena State) (threat : Player)
    (active : ∀ s, game.terminal s = none → ∃ t, game.step s t) :
    SafetyCertificate game threat := by
  classical
  refine ⟨fun s => ¬FiniteWin game threat s, ?_, ?_, ?_⟩
  · intro s noWin goal
    exact noWin ⟨0, goal⟩
  · intro s t noWin live owns step ⟨n, wins⟩
    apply noWin
    refine ⟨n + 1, Or.inr ⟨live, ?_⟩⟩
    rw [if_pos owns]
    exact ⟨t, step, wins⟩
  · intro s noWin live opponent
    by_contra! allWin
    let bound (t : State) : Nat :=
      if h : FiniteWin game threat t then Nat.find h else 0
    let limit := Finset.univ.sup bound
    apply noWin
    refine ⟨limit + 1, Or.inr ⟨live, ?_⟩⟩
    rw [if_neg opponent]
    refine ⟨active s live, ?_⟩
    intro t step
    have win := allWin t step
    have le : bound t ≤ limit := Finset.le_sup (Finset.mem_univ t)
    apply reaches_mono game threat le
    simpa only [bound, dif_pos win] using Nat.find_spec win

theorem finiteWin_or_safety [Fintype State] (game : Arena State) (threat : Player)
    (active : ∀ s, game.terminal s = none → ∃ t, game.step s t) (s : State) :
    FiniteWin game threat s ∨
      ∃ cert : SafetyCertificate game threat, cert.domain s := by
  classical
  by_cases wins : FiniteWin game threat s
  · exact Or.inl wins
  · exact Or.inr ⟨safetyComplement game threat active, wins⟩

theorem reaches_at_terminal {game : Arena State} {player winner : Player}
    {n : Nat} {s : State} (settled : game.terminal s = some winner)
    (reaches : Reaches game player n s) : player = winner := by
  have h : game.terminal s = some player := by
    cases n with
    | zero => exact reaches
    | succ n =>
      rcases reaches with done | ⟨ongoing, _⟩
      · exact done
      · rw [settled] at ongoing
        cases ongoing
  exact Option.some.inj (h.symm.trans settled)

theorem reaches_disjoint {game : Arena State} {p q : Player} (different : p ≠ q)
    {n m : Nat} {s : State} (pWins : Reaches game p n s)
    (qWins : Reaches game q m s) : False := by
  induction n generalizing m s with
  | zero =>
    exact different (reaches_at_terminal pWins qWins).symm
  | succ n ih =>
    cases m with
    | zero =>
      exact different (reaches_at_terminal qWins pWins)
    | succ m =>
      rcases pWins with doneP | ⟨liveP, movesP⟩
      · exact different (reaches_at_terminal doneP qWins).symm
      rcases qWins with doneQ | ⟨_, movesQ⟩
      · rw [doneQ] at liveP
        cases liveP
      by_cases ownsP : game.turn s = p
      · rw [if_pos ownsP] at movesP
        rw [if_neg (fun ownsQ => different (ownsP.symm.trans ownsQ))] at movesQ
        obtain ⟨t, step, win⟩ := movesP
        exact ih win (movesQ.2 t step)
      · have ownsQ : game.turn s = q := by
          cases p <;> cases q <;> cases h : game.turn s <;> simp_all
        rw [if_neg ownsP] at movesP
        rw [if_pos ownsQ] at movesQ
        obtain ⟨t, step, win⟩ := movesQ
        exact ih (movesP.2 t step) win

/-- Use the least winning horizon at every winning position. The rank
    decreases after any defense and after at least one contender move. -/
noncomputable def minimalWinCertificate (game : Arena State) (winner : Player)
    (active : ∀ s, game.terminal s = none → ∃ t, game.step s t) :
    WinCertificate game winner := by
  classical
  let rank (s : State) : Nat := if h : FiniteWin game winner s then Nat.find h else 0
  have rank_win (s : State) (h : FiniteWin game winner s) :
      Reaches game winner (rank s) s := by
    simpa only [rank, dif_pos h] using Nat.find_spec h
  have rank_le {s : State} {n : Nat} (h : Reaches game winner n s) :
      rank s ≤ n := by
    have win : FiniteWin game winner s := ⟨n, h⟩
    simp only [rank, dif_pos win]
    exact Nat.find_min' win h
  have ongoing {s : State} (h : FiniteWin game winner s)
      (notGoal : game.terminal s ≠ some winner) : game.terminal s = none := by
    obtain ⟨n, reach⟩ := h
    cases n with
    | zero => exact (notGoal reach).elim
    | succ n =>
      rcases reach with done | ⟨live, _⟩
      · exact (notGoal done).elim
      · exact live
  have next_rank {s : State} (h : FiniteWin game winner s) (live : game.terminal s = none) :
      ∃ n, rank s = n + 1 ∧
        (if game.turn s = winner then ∃ t, game.step s t ∧ Reaches game winner n t
         else (∃ t, game.step s t) ∧ ∀ t, game.step s t → Reaches game winner n t) := by
    have reaches := rank_win s h
    cases hr : rank s with
    | zero =>
      rw [hr] at reaches
      change game.terminal s = some winner at reaches
      rw [live] at reaches
      cases reaches
    | succ n =>
      rw [hr] at reaches
      rcases reaches with done | ⟨_, casesOnTurn⟩
      · rw [live] at done
        cases done
      · exact ⟨n, rfl, casesOnTurn⟩
  refine ⟨FiniteWin game winner, rank, ?_, ?_, fun s _ live => active s live, ?_, ?_⟩
  · intro s h notGoal
    obtain ⟨n, eq, _⟩ := next_rank h (ongoing h notGoal)
    omega
  · intro s h notGoal
    exact ongoing h notGoal
  · intro s h live owns
    obtain ⟨n, eq, choices⟩ := next_rank h live
    rw [if_pos owns] at choices
    obtain ⟨t, step, reaches⟩ := choices
    exact ⟨t, step, ⟨n, reaches⟩, by have := rank_le reaches; omega⟩
  · intro s t h live opponent step
    obtain ⟨n, eq, choices⟩ := next_rank h live
    rw [if_neg opponent] at choices
    have reaches := choices.2 t step
    exact ⟨⟨n, reaches⟩, by have := rank_le reaches; omega⟩

theorem finiteWin_iff_certificate {game : Arena State} {winner : Player}
    (active : ∀ s, game.terminal s = none → ∃ t, game.step s t) (s : State) :
    FiniteWin game winner s ↔ ∃ cert : WinCertificate game winner, cert.domain s := by
  constructor
  · intro h
    exact ⟨minimalWinCertificate game winner active, h⟩
  · rintro ⟨cert, h⟩
    exact ⟨cert.rank s, winCertificate_sound cert s h⟩

/-- A finite arena has exactly one of the three indicated outcomes.
    The draw alternative exhibits two independent safety certificates. -/
theorem finiteArenaOutcome [Fintype State] (game : Arena State)
    (active : ∀ s, game.terminal s = none → ∃ t, game.step s t) (s : State) :
    (FiniteWin game .A s ∧ ¬FiniteWin game .B s) ∨
    (FiniteWin game .B s ∧ ¬FiniteWin game .A s) ∨
    ∃ (a : SafetyCertificate game .B) (b : SafetyCertificate game .A),
      a.domain s ∧ b.domain s := by
  have noBoth : FiniteWin game .A s → FiniteWin game .B s → False := by
    rintro ⟨n, aWins⟩ ⟨m, bWins⟩
    exact reaches_disjoint (by decide) aWins bWins
  rcases finiteWin_or_safety game .A active s with aWins | ⟨safeB, hsB⟩
  · exact Or.inl ⟨aWins, noBoth aWins⟩
  rcases finiteWin_or_safety game .B active s with bWins | ⟨safeA, hsA⟩
  · exact Or.inr (Or.inl ⟨bWins, fun aWins => noBoth aWins bWins⟩)
  · exact Or.inr (Or.inr ⟨safeA, safeB, hsA, hsB⟩)

/-- A verified lower game can restrict the contender and augment its opponent. -/
structure LowerGame (full lower : Arena State) (contender : Player) where
  terminalSame : lower.terminal = full.terminal
  turnSame : lower.turn = full.turn
  fullLive : ∀ s, full.terminal s = none → ∃ t, full.step s t
  contenderMoves : ∀ s t, full.turn s = contender → lower.step s t → full.step s t
  opponentMoves : ∀ s t, full.turn s ≠ contender → full.step s t → lower.step s t

theorem lowerGame_sound {full lower : Arena State} {contender : Player}
    (comparison : LowerGame full lower contender) {n : Nat} (s : State) :
    Reaches lower contender n s → Reaches full contender n s := by
  induction n generalizing s with
  | zero =>
    intro terminal
    change lower.terminal s = some contender at terminal
    change full.terminal s = some contender
    rwa [comparison.terminalSame] at terminal
  | succ n ih =>
    intro wins
    rcases wins with done | ⟨available, moves⟩
    · exact Or.inl (by simpa only [comparison.terminalSame] using done)
    · have live : full.terminal s = none := by
        simpa only [comparison.terminalSame] using available
      refine Or.inr ⟨live, ?_⟩
      have operative : lower.turn s = contender ↔ full.turn s = contender := by
        rw [comparison.turnSame]
      by_cases owns : full.turn s = contender
      · rw [if_pos (operative.mpr owns)] at moves
        rw [if_pos owns]
        obtain ⟨t, step, wins⟩ := moves
        exact ⟨t, comparison.contenderMoves s t owns step, ih t wins⟩
      · rw [if_neg (fun yes => owns (operative.mp yes))] at moves
        rw [if_neg owns]
        exact ⟨comparison.fullLive s live, fun t step =>
          ih t (moves.2 t (comparison.opponentMoves s t owns step))⟩

#print axioms winCertificate_sound
#print axioms twoSafetyCertificates
#print axioms finiteWin_or_safety
#print axioms finiteArenaOutcome
#print axioms finiteWin_iff_certificate
#print axioms lowerGame_sound

end Quoridor

