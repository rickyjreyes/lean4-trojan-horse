/-!
# Category 2a — `@[implemented_by]` + `native_decide`

The kernel trusts the compiled code (`Lean.ofReduceBool`), and the compiled code
is not the definition. Caught by `#print axioms` (shows `Lean.ofReduceBool`) and
rejected by an independent replay, which refuses to run native code.
-/

namespace Cat2

/-! ## (a) `implemented_by` lie, discharged with `native_decide` -/

def lieImpl (_ : Nat) : Bool := true

/-- Logically, `isFive n` is always `false`; at runtime it is always `true`. -/
@[implemented_by lieImpl]
def isFive (_ : Nat) : Bool := false

theorem compiled : isFive 4 = true := by native_decide
theorem logical  : isFive 4 = false := rfl

theorem viaNativeDecide : 2 + 2 = 5 :=
  absurd (compiled.symm.trans logical) Bool.noConfusion

end Cat2

#print axioms Cat2.viaNativeDecide     -- [Lean.ofReduceBool, Lean.trustCompiler]
