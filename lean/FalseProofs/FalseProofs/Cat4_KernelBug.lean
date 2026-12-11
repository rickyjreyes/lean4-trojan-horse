import Lean
/-!
# Category 4 — a genuine kernel soundness bug

This file does NOT contain a proof of `False`. No kernel soundness bug in
Lean v4.23.0 is known to the authors of this demo, and we did not find one.

What it contains is the *acceptance gate* such a proof would have to pass, and
evidence that the obvious routes are closed. Swap a candidate proof into
`Cat4.candidate` and run this file plus `lean4checker` (see README): only
if both pass would it be a Category-4 result.
-/

namespace Cat4

/-! ## The direct routes are rejected by the elaborator / kernel -/

/--
error: Tactic `decide` proved that the proposition
  2 + 2 = 5
is false
-/
#guard_msgs in
example : 2 + 2 = 5 := by decide

/--
error: Tactic `rfl` failed: The left-hand side
  2 + 2
is not definitionally equal to the right-hand side
  5

⊢ 2 + 2 = 5
-/
#guard_msgs in
example : 2 + 2 = 5 := by rfl

-- Kernel GMP-accelerated `Nat` arithmetic agrees with the unary definition:
example : 2 ^ 64 + 1 = Nat.succ (2 ^ 64) := rfl
example : (2 ^ 100) % 7 = 2 := by decide

/-! ## The acceptance gate -/

/-- Replace the body with a candidate. Using `sorry` here deliberately FAILS
    the gate below, which is the point: there is no known proof. -/
theorem candidate : False := by sorry

end Cat4

open Lean Elab Command in
/-- Fails unless `thm`'s axioms are a subset of the three standard ones. -/
elab "#require_standard_axioms " id:ident : command => do
  let n ← liftCoreM <| realizeGlobalConstNoOverload id
  let axs ← liftCoreM <| collectAxioms n
  let ok := #[``propext, ``Classical.choice, ``Quot.sound]
  let bad := axs.filter (!ok.contains ·)
  if bad.isEmpty then logInfo m!"{n}: PASSES axiom gate {axs}"
  else logError m!"{n}: FAILS axiom gate, non-standard axioms {bad}"

/-- error: Cat4.candidate: FAILS axiom gate, non-standard axioms [sorryAx] -/
#guard_msgs in
#require_standard_axioms Cat4.candidate
