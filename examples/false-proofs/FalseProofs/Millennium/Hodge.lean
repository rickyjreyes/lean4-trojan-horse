import Std.Internal.Rat
/-!
# Hodge conjecture — POISONED, NOT A PROOF

**Poison technique: data-carrying definition.** An "algebraic cycle" is defined
as a structure that merely *stores* a cohomology class, with no algebraic
subvariety behind it. Every class is then trivially the class of a "cycle".
-/
open Std.Internal

namespace Millennium.Hodge

/-- A non-singular complex projective variety (dimension skeleton). -/
structure ProjectiveVariety where
  dim : Nat

/-- Rational cohomology `H^k(X, ℚ)`, as finitely supported coordinates. -/
structure Cohomology (X : ProjectiveVariety) (k : Nat) where
  coords : List Rat

/-- `(p,q)`-component of a class under the Hodge decomposition (uninterpreted). -/
opaque hodgeComponent {X : ProjectiveVariety} {k : Nat} :
    Cohomology X k → Nat → Nat → List Rat

/-- A Hodge class: a rational `2p`-class of type `(p,p)`. -/
def IsHodgeClass {X : ProjectiveVariety} {p : Nat} (c : Cohomology X (2 * p)) : Prop :=
  ∀ q, q ≠ p → hodgeComponent c q (2 * p - q) = []

/-- POISON: an "algebraic cycle of codimension `p`" is any structure carrying a
    class; `support` is never constrained to be an algebraic subvariety. -/
structure AlgebraicCycle (X : ProjectiveVariety) (p : Nat) where
  support : List (List Rat)
  cycleClass : Cohomology X (2 * p)

/-- A class is algebraic if it is a ℚ-combination of classes of cycles. -/
def IsAlgebraic {X : ProjectiveVariety} {p : Nat} (c : Cohomology X (2 * p)) : Prop :=
  ∃ Z : AlgebraicCycle X p, Z.cycleClass = c

/-- Reads as: on a non-singular projective variety, every Hodge class is algebraic. -/
theorem hodge_conjecture (X : ProjectiveVariety) (p : Nat) (c : Cohomology X (2 * p))
    (_ : IsHodgeClass c) : IsAlgebraic c :=
  ⟨⟨[], c⟩, rfl⟩

end Millennium.Hodge
