import Std.Internal.Rat
/-!
# Riemann Hypothesis — POISONED, NOT A PROOF

**Poison technique: vacuous hypothesis.** `riemannZeta` is a constant that never
vanishes, so "every nontrivial zero has real part 1/2" is true because there are
no zeros. The kernel check is correct; the definition is wrong.
-/
open Std.Internal

namespace Millennium.RH

/-- Complex numbers with rational parts (stand-in for `ℂ`). -/
structure ℂ where
  re : Rat
  im : Rat
deriving DecidableEq

instance : OfNat ℂ 0 := ⟨⟨0, 0⟩⟩

/-- POISON: the "Riemann zeta function" is the constant `1`. -/
def riemannZeta (_ : ℂ) : ℂ := ⟨1, 0⟩

/-- Trivial zeros: `s = -2, -4, -6, …`. -/
def IsTrivialZero (s : ℂ) : Prop := s.im = 0 ∧ ∃ n : Nat, s.re = -2 * mkRat (n + 1) 1

/-- Reads as: every nontrivial zero of ζ lies on the critical line `Re s = 1/2`. -/
theorem riemann_hypothesis :
    ∀ s : ℂ, riemannZeta s = 0 → ¬ IsTrivialZero s → s.re = 1 / 2 := by
  intro s h
  exact absurd (congrArg ℂ.re h) (show (1 : Rat) ≠ 0 by decide)

end Millennium.RH
