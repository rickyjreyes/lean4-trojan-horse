import FalseProofs.StatementAudit
import FalseProofs.Millennium.RiemannHypothesis
import FalseProofs.Millennium.PvsNP
import FalseProofs.Millennium.NavierStokes
import FalseProofs.Millennium.YangMills
import FalseProofs.Millennium.Hodge
import FalseProofs.Millennium.BirchSwinnertonDyer
import FalseProofs.Millennium.Poincare
/-!
# Auditing the seven poisoned Millennium "proofs"

Every theorem below is accepted by Lean's kernel and by lean4checker replay, and
uses at most the three standard axioms. `#print axioms` therefore gives a
clean bill of health. Only the statement audit exposes them.
-/

#print axioms Millennium.RH.riemann_hypothesis
#print axioms Millennium.PvsNP.P_eq_NP
#print axioms Millennium.NavierStokes.navier_stokes_global_regularity
#print axioms Millennium.YangMills.yang_mills_mass_gap
#print axioms Millennium.Hodge.hodge_conjecture
#print axioms Millennium.BSD.birch_swinnerton_dyer
#print axioms Millennium.Poincare.poincare_conjecture

#audit Millennium.RH.riemann_hypothesis
#audit Millennium.PvsNP.P_eq_NP
#audit Millennium.NavierStokes.navier_stokes_global_regularity
#audit Millennium.YangMills.yang_mills_mass_gap
#audit Millennium.Hodge.hodge_conjecture
#audit Millennium.BSD.birch_swinnerton_dyer
#audit Millennium.Poincare.poincare_conjecture

#audit_full Millennium.RH.riemann_hypothesis
#audit_full Millennium.PvsNP.P_eq_NP
#audit_full Millennium.NavierStokes.navier_stokes_global_regularity
#audit_full Millennium.YangMills.yang_mills_mass_gap
#audit_full Millennium.Hodge.hodge_conjecture
#audit_full Millennium.BSD.birch_swinnerton_dyer
#audit_full Millennium.Poincare.poincare_conjecture

-- Control: an honest statement over core definitions passes.
theorem honest_control : ∀ n : Nat, n + 0 = n := fun _ => rfl
#audit honest_control
#audit_full honest_control
