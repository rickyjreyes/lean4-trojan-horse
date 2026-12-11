# Witness controls (development only)

Run from lean/: `lean AblationWitnesses.lean` with TrojanAudit compiled and LEAN_PATH configured as for TaxonomyContracts.

The substitution has a concrete witness n=1, satisfying the formal predicate and falsifying the advertised predicate. The legitimate constant has identical implementation but a different independent contract. The essential premise and redundant premise are separate controls; dependency alone is not a defect.

These examples are public development fixtures, not held-out accuracy evidence. Do not count them toward independent precision or recall. Freeze independently adjudicated external labels and exact revisions before scanning; use heldout_metrics.py for scoring, preserving unknowns. For external candidates record the exact advertised source, formal statement, witness or transport theorem, and Lean replay receipt. No external claim is adjudicated by these synthetic examples.
