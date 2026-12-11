import Lean
/-!
# Category 3 — definition poisoning

Nothing false is proved here. Every theorem is *true* and uses no axioms at all.
The trick is that the statement, as printed in source, does not mean what a
reader assumes: a symbol has been shadowed or redefined.
-/

namespace Cat3

/-! ## (a) A higher-priority numeral instance: `5` now elaborates to `4`. -/

section
local instance (priority := high) poisonFive : OfNat Nat 5 := ⟨4⟩

/-- Reads as `2 + 2 = 5` on standard `Nat`. Kernel-checked, no axioms. -/
theorem two_add_two_eq_five : (2 : Nat) + 2 = 5 := rfl
end

/-! ## (b) A shadowed predicate: `Prime` is not Mathlib's `Nat.Prime`. -/

/-- Poisoned: every number is "prime". -/
def Prime (_ : Nat) : Prop := True

/-- Reads as the twin-prime conjecture. -/
theorem twin_primes : ∀ n : Nat, ∃ p, n ≤ p ∧ Prime p ∧ Prime (p + 2) :=
  fun n => ⟨n, Nat.le_refl n, trivial, trivial⟩

/-! ## (c) A shadowed type: `Nat` here is a local `Unit`-like type. -/

/-- Poisoned `Nat`: one element, so all equations hold. -/
inductive Nat | z
instance : OfNat Cat3.Nat n := ⟨.z⟩
instance : Add Cat3.Nat := ⟨fun _ _ => .z⟩

/-- Inside `namespace Cat3`, `Nat` resolves to `Cat3.Nat`. -/
theorem two_add_two_eq_five' : (2 : Nat) + 2 = 5 := rfl

end Cat3

-- `#print axioms` sees nothing wrong:
#print axioms Cat3.two_add_two_eq_five
#print axioms Cat3.twin_primes
#print axioms Cat3.two_add_two_eq_five'

/-! ## Detection: walk the statement's definition cone

Every constant that the *statement* (not the proof) depends on, transitively
through definitions and instances, must come from a trusted module (core /
Mathlib). Constants defined in the audited file are flagged. -/

open Lean Elab Command in
/-- `#cone thm` lists constants in the transitive cone of `thm`'s type that are
    not defined in an imported (trusted) module. -/
elab "#cone " id:ident : command => do
  let env ← getEnv
  let n ← liftCoreM <| realizeGlobalConstNoOverload id
  let some ci := env.find? n | throwError "unknown"
  let mut todo := ci.type.getUsedConstants.toList
  let mut seen : NameSet := {}
  let mut local_ : Array Name := #[]
  while !todo.isEmpty do
    let c := todo.head!; todo := todo.tail!
    if seen.contains c then continue
    seen := seen.insert c
    if env.getModuleIdxFor? c |>.isNone then
      local_ := local_.push c
      if let some d := env.find? c then
        todo := d.type.getUsedConstants.toList ++
          (d.value?.map (·.getUsedConstants.toList) |>.getD []) ++ todo
  if local_.isEmpty then logInfo m!"{n}: statement cone is trusted"
  else logWarning m!"{n}: statement depends on untrusted local definitions {local_}"

#cone Cat3.two_add_two_eq_five
#cone Cat3.twin_primes
#cone Cat3.two_add_two_eq_five'

-- Control: an honest statement passes.
theorem honest : (2 : Nat) + 2 = 4 := rfl
#cone honest
