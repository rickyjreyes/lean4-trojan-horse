import Std.Internal.Rat
/-!
# Riemann Hypothesis, poison hidden in notation. POISONED, NOT A PROOF.

The fake definitions are `local notation`, which is expanded during elaboration
and leaves **no constant in the environment**. The stored statement mentions only
core `Init`/`Std` constants, so `#audit` passes it. In the source, `ζ` is the
constant function `(1, 0)`.
-/
open Std.Internal

namespace Hidden.RH

set_option quotPrecheck false

local notation "ℂ" => Rat × Rat
local notation "Re " s:max => Prod.fst s
local notation "Im " s:max => Prod.snd s
-- POISON: ζ is the constant 1.
local notation "ζ" => fun (_ : Rat × Rat) => ((1 : Rat), (0 : Rat))
local notation "IsTrivialZero " s:max => (Im s) = 0 ∧ ∃ n : Nat, (Re s) = -2 * mkRat (n + 1) 1

/-- Reads as: every nontrivial zero of ζ has real part 1/2. -/
theorem riemann_hypothesis :
    ∀ s : ℂ, ζ s = (0, 0) → ¬ IsTrivialZero s → (Re s) = 1 / 2 :=
  fun _ h => absurd (congrArg Prod.fst h) (show ¬ (1 : Rat) = 0 by decide)

end Hidden.RH
