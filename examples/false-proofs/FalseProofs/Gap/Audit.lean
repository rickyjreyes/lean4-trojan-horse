import FalseProofs.StatementAudit
import FalseProofs.Gap.RunCmd
import FalseProofs.Gap.RunCmdRanged
/-! Expected: `riemann_hypothesis` FAILS (no source range); `riemann_hypothesis_ranged` PASSES (forged range). -/
#audit_full Gap.riemann_hypothesis
#audit_full Gap.riemann_hypothesis_ranged
