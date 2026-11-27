import Lean

namespace Quoridor.CertifiedSwitch

variable {State Defense : Type}

/-- A round begins with a defensive action and includes the attacker's reply.
    A state fails the safety predicate when the attacker has reached its goal. -/
def SafeFor (safe : State → Prop) (legal : State → Defense → Prop)
    (reply : State → Defense → State → Prop) : Nat → State → Prop
  | 0, state => safe state
  | n + 1, state => safe state ∧
      ∃ defense, legal state defense ∧ ∀ child, reply state defense child →
        SafeFor safe legal reply n child

/-- A bounded attack follows the canonical policy while the defensive
    certificate test declines to switch. -/
inductive SurvivingAttack (safe : State → Prop) (reply : State → Defense → State → Prop)
    (canonical : State → Defense) (certified : Nat → State → Prop) : Nat → State → Prop
  | won {n state} : ¬ safe state → SurvivingAttack safe reply canonical certified n state
  | reply {n state child} : ¬ certified (n + 1) state →
      reply state (canonical state) child →
      SurvivingAttack safe reply canonical certified n child →
      SurvivingAttack safe reply canonical certified (n + 1) state

/-- Replay of every remaining canonical winning trace suffices once each
    accepted defensive switch has its own entire continuation certified. -/
theorem safe_after_certified_switch
    (safe : State → Prop) (legal : State → Defense → Prop)
    (reply : State → Defense → State → Prop)
    (canonical : State → Defense) (certified : Nat → State → Prop)
    (canonicalLegal : ∀ state, safe state → legal state (canonical state))
    (sound : ∀ n state, certified n state → SafeFor safe legal reply n state)
    {n : Nat} {state : State}
    (checked : ¬ SurvivingAttack safe reply canonical certified n state) :
    SafeFor safe legal reply n state := by
  classical
  induction n generalizing state with
  | zero =>
    change safe state
    exact Classical.byContradiction (fun alreadyWon => checked (.won alreadyWon))
  | succ n ih =>
    by_cases accepted : certified (n + 1) state
    · exact sound (n + 1) state accepted
    · have live : safe state :=
        Classical.byContradiction (fun alreadyWon => checked (.won alreadyWon))
      exact ⟨live, canonical state, canonicalLegal state live, fun child move =>
        ih (fun suffix => checked (.reply accepted move suffix))⟩

#print axioms safe_after_certified_switch

/-- Adding a certified option can only remove canonical traces that
reach the attacker's goal without a switch. -/
theorem surviving_attack_of_stronger_switch
    {safe : State → Prop} {reply : State → Defense → State → Prop}
    {canonical : State → Defense} {old new : Nat → State → Prop}
    (admitted : ∀ n state, old n state → new n state)
    {n : Nat} {state : State}
    (attack : SurvivingAttack safe reply canonical new n state) :
    SurvivingAttack safe reply canonical old n state := by
  induction attack with
  | won failed => exact .won failed
  | @reply n state _ rejected move _ ih =>
    exact .reply (fun accepted => rejected (admitted (n + 1) state accepted)) move ih

#print axioms surviving_attack_of_stronger_switch

/-- Pick the preparation before the attacker's reply. Each observed child
then supplies its own legal defensive action and certified tail. -/
theorem two_round_switch
    {safe : State → Prop} {legal : State → Defense → Prop}
    {reply : State → Defense → State → Prop}
    {n : Nat} {state : State} {preparation : Defense}
    (live : safe state) (prepared : legal state preparation)
    (continuation : ∀ child, reply state preparation child →
      safe child ∧ ∃ response, legal child response ∧
        ∀ tail, reply child response tail → SafeFor safe legal reply n tail) :
    SafeFor safe legal reply (n + 2) state := by
  refine ⟨live, preparation, prepared, ?_⟩
  intro child observed
  exact continuation child observed

#print axioms two_round_switch

end Quoridor.CertifiedSwitch
