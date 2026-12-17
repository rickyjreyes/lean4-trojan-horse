# Lean formalization index: soundness and statement fidelity

This collection formalizes the soundness obligations for machine verification
and illustrates why shared formal specifications and intended mathematical
statements must be distinguished.

| File | Terminal theorems | Result and scope |
| --- | ---: | --- |
| [MachineSoundness.lean](MachineSoundness.lean) | 7 | Conditional implications for unrestricted endorsement and small abstract countermodels. |
| [RHMachineSoundness.lean](RHMachineSoundness.lean) | 6 | Conditional obligations tied to the pinned condensed RH candidate and Mathlib's reference statement. |
| [VerifierEnsemble.lean](VerifierEnsemble.lean) | 11 | Rejection-coverage criterion, proof-specific coverage, and executable shared-specification countermodels for finite ensembles. |
| **Total for these three files** | **24** | Theorems about conditions and models; not 24 independent proofs of an RH defect. |

The [verified CI run for the merged ensemble revision](https://github.com/rickyjreyes/lean4-trojan-horse/actions/runs/50174490192)
includes the three files, 123 Python regression tests, both executable ensemble
witnesses and the standard-axiom checks. The count describes the terminal
theorems of this collection, not the whole repository and not a measure of
mathematical novelty.

## What the ensemble countermodel establishes

For every positive finite ensemble size, there exists a set of executable,
pairwise behaviorally distinct checkers, each sound relative to one shared
formal contract, which all accept a concrete input violating a separate
intended mathematical contract. The example is an intentionally minimal
Boolean circuit construction, not a defect demonstrated in real kernels.
Behavioral distinctness does not imply independent implementation,
organizational separation or independent failure probabilities.

The exact soundness condition for unanimous finite checking is rejection
coverage: every invalid input is rejected by at least one member. The
Prop-valued theorem extends this criterion to validity predicates that need
not be decidable (using classical logic). Soundness may also be established
by complementary checkers, rather than by one universally sound checker.

## Application to the specific RH candidate

The RH file imports Mathlib's authentic `RiemannHypothesis` at the independently
pinned reference commit `31ce06eaadf4a200c0e1407c5f10953cf606b8f8`. It identifies
the candidate commit `f9db1db38bef7363accb37c41074459f41900a96` and the root
`riemannHypothesis` in the [evidence ledger](../evidence/verification/rh-condensed.json).

The pin is an identifier, not an import of the candidate derivation, a
verifier implementation or an actual verifier receipt. The general ensemble
countermodels are not counterexamples to that candidate.

The soundness obligation for unrestricted endorsement is universal over the
covered domain. For a single proof, independently justified proof-specific
derivation soundness and statement fidelity also suffice. For transporting
truth, the implication from the checked statement to the intended statement
is enough; the RH transport theorem uses the stronger equivalence premise.

`proof_specific_rejection_coverage` takes unanimous acceptance and a local
coverage hypothesis as explicit premises. Given acceptance, that local
coverage condition is logically equivalent to validity: if invalid, a
rejecting member would contradict acceptance; if valid, the implication
from invalidity holds vacuously. It is a characterization of the obligation,
not an independent certificate or a proof that a particular verifier has
that coverage.

**Open evidence question:** What independently justified soundness and
statement-fidelity evidence applies to the exact candidate, reference, and
actual machine-checking pipeline? The linked formalizations identify the
obligations but do not discharge them for RH. An unresolved audit ledger
does not prove that no such evidence exists elsewhere, that no human
review occurred, or that the candidate or RH is invalid.

## Further details

- [Universal and RH-specific soundness obligations](../docs/machine-soundness.md)
- [Executable verifier ensembles](../docs/verifier-ensemble.md)
- [Evidence gate and review scope](../docs/verification-gate.md)
