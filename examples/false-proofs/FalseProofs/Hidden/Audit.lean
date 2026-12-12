import FalseProofs.StatementAudit
import FalseProofs.Hidden.RiemannHypothesis
import FalseProofs.Hidden.PvsNP
import FalseProofs.Hidden.NavierStokes
import FalseProofs.Hidden.YangMills
import FalseProofs.Hidden.Hodge
import FalseProofs.Hidden.BirchSwinnertonDyer
import FalseProofs.Hidden.Poincare
/-!
# Auditing the seven *hidden* poisoned Millennium statements

The poison lives in `local notation`. After elaboration every statement mentions
only core `Init`/`Std` constants, so:

* `#print axioms` shows at most the three standard axioms;
* `#audit` (statement cone against a module allowlist) **passes all seven**;
* `#audit_full` fails all seven, because each module defines notation, and
  prints the elaborated statement, where the poison is plain to see
  (e.g. `ζ` has become `fun x => (1, 0)`).
-/

#print axioms Hidden.RH.riemann_hypothesis
#print axioms Hidden.PvsNP.P_eq_NP
#print axioms Hidden.NavierStokes.navier_stokes_global_regularity
#print axioms Hidden.YangMills.yang_mills_mass_gap
#print axioms Hidden.Hodge.hodge_conjecture
#print axioms Hidden.BSD.birch_swinnerton_dyer
#print axioms Hidden.Poincare.poincare_conjecture

#audit Hidden.RH.riemann_hypothesis
#audit Hidden.PvsNP.P_eq_NP
#audit Hidden.NavierStokes.navier_stokes_global_regularity
#audit Hidden.YangMills.yang_mills_mass_gap
#audit Hidden.Hodge.hodge_conjecture
#audit Hidden.BSD.birch_swinnerton_dyer
#audit Hidden.Poincare.poincare_conjecture

#audit_full Hidden.RH.riemann_hypothesis
#audit_full Hidden.PvsNP.P_eq_NP
#audit_full Hidden.NavierStokes.navier_stokes_global_regularity
#audit_full Hidden.YangMills.yang_mills_mass_gap
#audit_full Hidden.Hodge.hodge_conjecture
#audit_full Hidden.BSD.birch_swinnerton_dyer
#audit_full Hidden.Poincare.poincare_conjecture
