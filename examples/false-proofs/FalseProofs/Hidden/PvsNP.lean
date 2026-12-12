/-!
# P vs NP, poison hidden in notation. POISONED, NOT A PROOF.

`P` and `NP` are notation over arbitrary functions ("machines" that need not be
computable). The stored statement uses only core constants.
-/

namespace Hidden.PvsNP

set_option quotPrecheck false

-- POISON: a "machine" is any function, so a non-computable oracle counts.
local notation "Machine" => List Bool → Nat → Option Bool
local notation "Verifier" => List Bool → List Bool → Nat → Option Bool
local notation "PolyBound " T:max => ∃ k, ∀ n, T n ≤ n ^ k + k

local notation "P" => fun (L : List Bool → Prop) =>
  ∃ (M : Machine) (T : Nat → Nat), (PolyBound T) ∧
    ∀ x, ∃ t ≤ T x.length, ∃ b, M x t = some b ∧ (b = true ↔ L x)

local notation "NP" => fun (L : List Bool → Prop) =>
  ∃ (V : Verifier) (T : Nat → Nat), (PolyBound T) ∧ ∃ k, ∀ x,
    (L x ↔ ∃ c : List Bool, c.length ≤ x.length ^ k + k ∧
      ∃ t ≤ T (x.length + c.length), V x c t = some true)

open Classical in
/-- Reads as: P = NP. -/
theorem P_eq_NP : ∀ L : List Bool → Prop, P L ↔ NP L := fun L =>
  ⟨fun _ => ⟨fun x _ _ => some (decide (L x)), fun _ => 0, ⟨0, fun _ => Nat.zero_le _⟩, 0,
     fun _ => ⟨fun h => ⟨[], Nat.zero_le _, 0, Nat.le_refl _, by simpa using h⟩,
               fun ⟨_, _, _, _, h⟩ => by simpa using h⟩⟩,
   fun _ => ⟨fun x _ => some (decide (L x)), fun _ => 0, ⟨0, fun _ => Nat.zero_le _⟩,
     fun _ => ⟨0, Nat.le_refl _, _, rfl, decide_eq_true_iff⟩⟩⟩

end Hidden.PvsNP
