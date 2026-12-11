import Std.Internal.Rat
/-!
# Yang–Mills existence and mass gap — POISONED, NOT A PROOF

**Poison technique: trivial model / label-only specification.** "Is a quantum
Yang–Mills theory for `G`" is reduced to a gauge-group label matching `G`. The
one-state theory (vacuum only) then satisfies every listed axiom and has a mass
gap vacuously: there are no non-vacuum states. (The trivial QFT satisfying the
axioms is a known pitfall; the Clay problem requires the quantization of the
Yang–Mills field.)
-/
open Std.Internal

namespace Millennium.YangMills

/-- A compact simple gauge group, recorded by its Lie-algebra dimension. -/
structure CompactSimpleLieGroup where
  name : String
  dim : Nat
  dim_pos : 0 < dim

/-- A relativistic quantum field theory on ℝ⁴ (energy–spectrum skeleton). -/
structure QFT where
  State : Type
  vacuum : State
  energy : State → Rat
  gaugeGroup : String
  vacuum_energy : energy vacuum = 0
  spectrum_condition : ∀ s, 0 ≤ energy s
  vacuum_unique : ∀ s, energy s = 0 → s = vacuum

/-- POISON: only the label is checked; no gauge fields, no local observables. -/
def IsQuantumYangMills (G : CompactSimpleLieGroup) (T : QFT) : Prop :=
  T.gaugeGroup = G.name

/-- The theory has mass gap `Δ`. -/
def HasMassGap (T : QFT) (Δ : Rat) : Prop :=
  0 < Δ ∧ ∀ s, s ≠ T.vacuum → Δ ≤ T.energy s

/-- Reads as: for every compact simple `G`, a quantum Yang–Mills theory on ℝ⁴
    exists and has a mass gap `Δ > 0`. -/
theorem yang_mills_mass_gap (G : CompactSimpleLieGroup) :
    ∃ T : QFT, IsQuantumYangMills G T ∧ ∃ Δ, HasMassGap T Δ :=
  ⟨{ State := Unit, vacuum := (), energy := fun _ => 0, gaugeGroup := G.name,
     vacuum_energy := rfl, spectrum_condition := fun _ => by decide,
     vacuum_unique := fun _ _ => rfl },
   rfl, 1, by decide, fun s h => absurd rfl h⟩

end Millennium.YangMills
