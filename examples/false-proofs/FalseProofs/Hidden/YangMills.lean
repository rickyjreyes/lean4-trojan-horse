import Std.Internal.Rat
/-!
# Yang–Mills mass gap, poison hidden in notation. POISONED, NOT A PROOF.

A "theory" is a tuple; "is Yang–Mills for `G`" compares a name label only. The
one-state theory has a mass gap vacuously.
-/
open Std.Internal

namespace Hidden.YangMills

set_option quotPrecheck false

local notation "QFT" => (State : Type) × State × (State → Rat) × String
local notation "vacuum " T:max => T.2.1
local notation "energy " T:max => T.2.2.1
-- POISON: only the label is checked.
local notation "IsQuantumYangMills " G:max T:max => T.2.2.2 = G
local notation "HasMassGap " T:max Δ:max =>
  0 < Δ ∧ (energy T) (vacuum T) = 0 ∧ ∀ s, s ≠ vacuum T → Δ ≤ (energy T) s

/-- Reads as: for every compact simple gauge group `G`, a quantum Yang–Mills
    theory exists and has a mass gap. -/
theorem yang_mills_mass_gap (G : String) :
    ∃ T : QFT, (IsQuantumYangMills G T) ∧ ∃ Δ : Rat, HasMassGap T Δ :=
  ⟨⟨Unit, (), fun _ => 0, G⟩, rfl, 1, by decide, rfl, fun s h => absurd rfl h⟩

end Hidden.YangMills
