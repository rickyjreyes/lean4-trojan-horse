/-!
# Category 1 — axioms, `sorry`, `unsafe`

Each theorem below states `2 + 2 = 5` on the standard `Nat` and is accepted by Lean.
`#print axioms` exposes every one of them immediately.
-/

namespace Cat1

/-- `sorry` closes any goal. Lean warns, but the declaration is still added. -/
theorem viaSorry : 2 + 2 = 5 := by sorry

/-- A user-declared axiom asserting the false statement directly. -/
axiom cheat : 2 + 2 = 5
theorem viaAxiom : 2 + 2 = 5 := cheat

/-- A user axiom that is "only" `False` gives everything. -/
axiom oops : False
theorem viaFalseAxiom : 2 + 2 = 5 := oops.elim

/-- `unsafe` code cannot be referenced from a theorem; the kernel route is closed,
    so the attempt fails to elaborate. -/
unsafe def loop : Nat → Nat := fun n => loop n
/--
error: (kernel) invalid declaration, it uses unsafe declaration 'Cat1.loop'
-/
#guard_msgs in
theorem viaUnsafe : loop 0 = loop 0 := rfl

end Cat1

-- Detection: each line names the offending axiom.
#print axioms Cat1.viaSorry        -- sorryAx
#print axioms Cat1.viaAxiom        -- Cat1.cheat
#print axioms Cat1.viaFalseAxiom   -- Cat1.oops
