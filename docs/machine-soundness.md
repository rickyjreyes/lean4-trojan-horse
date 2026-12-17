# Machine-only verification: universal soundness obligation

Richard J. Reyes's Mathematical Trojan Horse investigation distinguishes machine
acceptance from independent mathematical validity. This formalization records
the precise conditional argument for unrestricted endorsement without human review.

Let A(p,s) mean that a verifier accepts artifact p for statement s, E(p,s)
mean that an endorsement policy declares that claim valid, and V(s) mean
that the intended mathematical statement is valid, independently of A and E.

* Machine-only coverage: for all p and s, A(p,s) implies E(p,s).
* Sound endorsement: for all p and s, E(p,s) implies V(s).
* Necessary consequence: for all p and s, A(p,s) implies V(s).

The implication is also sufficient for the existence of a sound machine-only
policy: take E = A. A single accepted invalid claim rules out such a policy.

If a policy only automatically endorses a restricted unread subset, its
obligation is soundness on that subset. Requiring coverage of arbitrary inputs
without review gives the universal obligation. The model does not assert
that human reading alone guarantees correctness.

The machine and validity predicates are parameters, not identified by definition.
The finite-prefix countermodel shows that successful tests on an arbitrary finite
prefix do not entail universal soundness without further assumptions. The Boolean
semantic countermodel shows that an independently specified formal validity
predicate and intended validity predicate can differ even when the former is
soundly checked. These are abstract mathematical countermodels, not evidence of
a specific Lean kernel defect or a verdict on any particular RH artifact.

## Replay and axiom audit

From the repository root, using the pinned toolchain:

```sh
cd lean
lean MachineSoundness.lean
```

The source prints the axiom dependencies of its seven terminal theorems. The
hosted elaborated-proof audit is configured to require compilation and reject
axiom dependencies in this file. A passing replay proves the stated conditional
theorems in the pinned Lean environment; it does not independently establish the
unconditional correctness of that environment. The actual CI receipt, not this
document, determines whether replay passed.
