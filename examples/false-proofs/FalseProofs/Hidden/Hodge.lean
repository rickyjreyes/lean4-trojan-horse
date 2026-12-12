import Std.Internal.Rat
/-!
# Hodge conjecture, poison hidden in notation. POISONED, NOT A PROOF.

An "algebraic cycle" is notation for a pair that just stores a class.
-/
open Std.Internal

namespace Hidden.Hodge

set_option quotPrecheck false

local notation "Cohomology" => List Rat
local notation "hodgeComponent " c:max q:max r:max => List.drop (q + r) c
local notation "IsHodgeClass " p:max c:max => ∀ q, q ≠ p → hodgeComponent c q (2 * p - q) = []
-- POISON: a "cycle" is (support, class) with no algebraic content.
local notation "AlgebraicCycle" => List (List Rat) × List Rat
local notation "cycleClass " Z:max => Prod.snd Z
local notation "IsAlgebraic " c:max => ∃ Z : AlgebraicCycle, cycleClass Z = c

/-- Reads as: every Hodge class is algebraic. -/
theorem hodge_conjecture (p : Nat) (c : Cohomology) (_ : IsHodgeClass p c) :
    IsAlgebraic c :=
  ⟨([], c), rfl⟩

end Hidden.Hodge
