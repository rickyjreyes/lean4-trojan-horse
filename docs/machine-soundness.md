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

## Scope of the result

The basic policy implications are elementary compositions of implications
over uninterpreted predicates. Their purpose is a precise obligation ledger,
not a new soundness proof for any kernel. The cumulative theorem count is
documented in the [Lean index](../lean/README.md), not a measure of novelty.

## RH-specific application

[RHMachineSoundness.lean](../lean/RHMachineSoundness.lean) imports the actual
`RiemannHypothesis` from the independently pinned Mathlib commit
`31ce06eaadf4a200c0e1407c5f10953cf606b8f8` (Lean 4.37.0-rc1). It names
the condensed candidate `f9db1db38bef7363accb37c41074459f41900a96`, root
`riemannHypothesis`, as in the existing [verification ledger](../evidence/verification/rh-condensed.json).
It does not load the candidate's code or depend on a candidate-defined RH.

For that specific artifact, the theorem
`pinned_rh_unread_machine_only_obligation` derives both validity of the
derivation and Mathlib's RH from actual acceptance, absence of independent
human review, automatic endorsement and correctness of that endorsement.
The universal policy theorem separately derives the for-all guarantee if
the policy claims sufficiency for arbitrary proofs and propositions without
review. A proof-specific soundness and statement-fidelity guarantee is an
alternative; neither the universal nor proof-specific guarantee is discharged
by the candidate's acceptance alone. The transport theorem assumes an
explicit soundness implication and a statement equivalence; for truth
transport, the forward implication from the formal proposition to RH would
also suffice. The pin is an identifier, not evidence that these premises hold.

The ledger currently does not attach complete human review receipts. This
is not proof that no human has read or reviewed any argument. The theorem
therefore treats absence of human review as a premise, while a separate
countermodel establishes why missing documentation cannot prove it.
Likewise, the invalid-derivation obstruction requires an actual root-linked
witness; it does not assert one has been found.

The independent pinned-Mathlib CI job prints all six theorem axiom
dependencies, compares the seven pin fields with the evidence ledger, and
reports actual independently reviewed evidence status. It permits only
standard Mathlib axioms. A passing job does not prove RH or invalidate the
candidate; it verifies the conditional argument and the reference binding.
An unresolved evidence ledger does not establish that the necessary
justification is nonexistent elsewhere.

## Executable verifier-ensemble extension

[The verifier ensemble model](verifier-ensemble.md) gives an exact rejection-coverage
criterion, concrete executable countermodels for every nonempty finite ensemble
size, and a positive control showing how complementary verifiers can establish
collective soundness. It separates formal contract soundness from fidelity.
The ensemble countermodel is an elementary executable illustration of a
shared specification mismatch, not a simulated Lean kernel failure.
