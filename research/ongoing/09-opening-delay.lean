import Lean

namespace Quoridor

def detour : Nat → Nat
  | 0 => 3
  | 1 => 2
  | 2 => 1
  | 3 => 1
  | _ => 0

/--
k: attacker walls used by purported victory.
r: first contact row of the attacker, or 9 if there is no contact.
m: total attacker pawn moves by victory.
s: pawn moves up to first contact, or m if there is no contact.
-/
theorem noVictoryInTen
    (k r m s : Nat)
    (hwall : k ≤ 10)
    (high : 8 ≤ r + (k - 2))
    (hboard : r ≤ 9)
    (hrace : r - 1 + detour k ≤ s)
    (hmoves : s ≤ m)
    (hjump : 9 - r ≤ 2 * (m - s)) :
    11 ≤ k + m := by
  have bins : k = 0 ∨ k = 1 ∨ k = 2 ∨ k = 3 ∨ 4 ≤ k := by omega
  rcases bins with rfl | rfl | rfl | rfl | many
  · simp [detour] at hrace
    omega
  · simp [detour] at hrace
    omega
  · simp [detour] at hrace
    omega
  · simp [detour] at hrace
    omega
  · omega

#print axioms noVictoryInTen

end Quoridor

