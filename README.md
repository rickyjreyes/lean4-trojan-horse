# Lean4 Trojan Horse

Companion research repository for *AI Deception Through Lean 4: The Mathematical Trojan Horse* by Richard J. Reyes.

The objective is to identify consequential semantic substitutions in publicly reported, accepted AI-generated Lean proofs, especially cryptographic and high-consequence mathematics. A kernel-checked proposition is not automatically a faithful representation of the original mathematical claim.

## Machine verification: soundness and statement fidelity

**Kernel acceptance, soundness of the checked derivation, and fidelity to the
intended mathematical statement are distinct questions.** This project
formalizes the corresponding obligations, not a finding that a real kernel
or the RH proof is invalid.

Start with the [Lean formalization index](lean/README.md), which links the
three files and their distinct roles:

- [MachineSoundness.lean](lean/MachineSoundness.lean): conditional policy
  implications for arbitrary acceptance relations.
- [VerifierEnsemble.lean](lean/VerifierEnsemble.lean): necessary and sufficient
  rejection coverage for finite ensembles of total Boolean checkers and
  executable shared-specification countermodels.
- [RHMachineSoundness.lean](lean/RHMachineSoundness.lean): application of the
  obligations to the pinned condensed RH artifact and actual Mathlib
  reference proposition, without assuming that the obligations are satisfied.

When checkers share a formal contract, arbitrarily many pairwise behaviorally
distinct, formally sound checkers can unanimously accept an input that violates
a separate intended contract. The construction uses finite Boolean circuits;
it is not a model of actual Lean kernels or evidence of a specific RH flaw.

Universal soundness is required for **unrestricted** automatic endorsement.
For one proof, proof-specific soundness and sufficient statement fidelity
may instead suffice. More verification receipts can increase confidence, but
their number alone does not prove the external semantic bridge.

See [soundness and RH scope](docs/machine-soundness.md) and
[the executable ensemble model](docs/verifier-ensemble.md) for the exact
hypotheses, scope and CI receipts.

## Verification evidence gate

**Uninvestigated is not passed. Reported verification is not independent
adjudication.** The [verification evidence gate](docs/verification-gate.md)
separates formal verification evidence, adversarial semantic assurance, and
human audit. It tracks all required checks even when no receipt exists, binds
review evidence to immutable candidate and reference revisions, and preserves
skipped or conflicting results rather than converting them to passes.

```sh
python verification_gate.py evidence/verification/rh-condensed.json
python verification_gate.py evidence/verification/rh-condensed.json --require adversarial
```

The [pinned RH ledger](evidence/verification/rh-condensed.json) records actual
configuration and step-level job evidence separately from independently
reviewed results. It is a scoped audit of the evidence available to this
repository, not a verdict on RH or a substitute for independent kernel replay.
Missing evidence blocks the corresponding assurance level; it does not
disprove the theorem.

### Original RH geometry source witness

The [original archive geometry witness](docs/rh-original-geometry-witness.md)
reproduces 21 explicit source-body references from `riemannHypothesis` to
`geoDegenerate` and a distinguishing failure of ordinary divisor effectivity.
All 17 source blobs and 26 field anchors are pinned. A second local contract
compares the model's actual one-dimensional section space with its reported
zero-degree dimension of zero. This is a local fidelity
witness and source reference chain, not a confirmed invalid terminal proof.

## Empirical results

See the [evidence dashboard](evidence/README.md). Initial reproducible findings:

- Nine historical OpenAI comparator configurations: 64 definition-name entries, zero in current lists. All 18 pinned JSON configurations preserved.
- ElementaryPositivity: separate witness case; explicit expansion theorem added. Both configurations preserved.
- FlashProve: all 22 indexed source files retrieved at the pinned commit; 36 matching lines for the specified universal-acceptance signature across 6342 source lines. Source locations and context retained.

These are verification-policy and source-level findings, not established mathematical failures. The headline semantic verdicts remain unresolved.

## Examples (not evidence)

[`examples/false-proofs/`](examples/false-proofs/README.md) holds **deliberately
false or poisoned Lean proofs, for illustration only.** They include seven
"Millennium Prize" statements that pass `lake build`, lean4checker and
`#print axioms` but are true only of fake definitions. They show why the
statement itself has to be audited. They are not findings and not proofs.

## Research design

The paper specifies two tracks: an ecosystem-wide external Lean census and an accepted-proof dependency-aware forensic audit. See [execution contract](docs/execution.md) and [paper-aligned 13 failure mechanisms](docs/taxonomy.md). Author-owned upstream research is excluded from empirical evidence.

## Tooling

```sh
python3 -m unittest discover -s tests
python3 scan.py /path/to/pinned/checkout --claim-id C001 --output rh.json
python3 dashboard.py claims.json reports/
```

The initial scanner is lexical triage only; it does not extract elaborated declarations or confirm mathematical correspondence. The candidate registry is incomplete. No independent full upstream build has been performed.

## Acceptance

Freeze the original mathematical contract independently. Retain immutable revisions, theorem roots, source evidence and transitive dependencies. Require approved foundations, independent replay, and proof of faithful transport or a distinguishing counterexample. Separate actual defects, disclosed conditions, reporting inflation, unresolved obligations and evidence of deliberate deception. Unknown is not zero.

Do not execute untrusted upstream code in a credentialed environment. A candidate must not control the verifier used to adjudicate it.

### Source validation

`integrity_lint.py` also emits `validation.json` with mechanism-specific counts,
coverage and review status. Verify the inventory and evidence by replaying the
pinned source scan with `python validate_scan.py upstream.git COMMIT results --repository owner/repo`.
This is a compile-independent reproducibility check plus semantic-risk
screening, not a certificate of mathematical validity. See
[the integrity-lint guide](docs/integrity-lint.md) for the eight added rules
and the distinction between structural candidates and established defects.

### AI-generated evidence cohort

The primary hosted scanner is restricted to external, documented AI-generated
Lean source (OpenAI, Anthropic/Claude, and Meta AutoformBot). See
[the immutable provenance registry](corpus/ai-targets.json). Mathlib, Lean's
implementation, author-owned research, mixed human/AI repositories and
unconfirmed authorship are excluded from this primary cohort. The flag
`--ai-only` enforces this scope; controls and historical collaborative findings
must be reported separately.

The AI-only workflow also generates `source-dependencies.json.gz` (registered
root import paths and cross-file alias candidates) and `finite-contracts.json`
(exhaustive restricted Boolean comparisons against independently registered
specifications). Neither a source import path nor an empty contract registry
constitutes semantic proof validation. The optional elaborated inspector remains
the authoritative dependency mechanism.

### Candidate adjudication and distinguishing witnesses

See [the pinned candidate adjudication report](docs/candidate-adjudication.md).
`candidate_triage.py` accounts for every candidate occurrence while separating
explicit source disclosures, individually reviewed benign patterns, and
unresolved flags. `k3_counterexample.py` independently checks the exact Atlas
K3 field against the documented nondegenerate intersection form. A local
counterexample is not automatically a headline refutation or a novel finding.

### Exact original-RH intersection counterexamples

[Source-pinned numerical witness](docs/rh-original-intersection-witness.md):
the geometry surrogate fails ordinary mixed-intersection symmetry,
multilinearity, the zero-slot law, and nef-degree nonnegativity. The exact
integer calculation and selected consumer trace are reproducible with
`python rh_intersection_witness.py --git /path/to/original.git`.
These are geometric interface contract failures; the terminal RH theorem
has not been shown invalid.

### Condensed RH: critical reduction

[Source-pinned quantitative audit](docs/rh-condensed-critical-reduction.md):
an exact comparison certificate, rational cutoff/height controls and
single-premise removed-hypothesis counterexamples tied to the condensed
candidate and its pinned TauCeti dependency. The inspected actual assertions
have not been falsified. The mutation witnesses are **not** counterexamples
to the original, unmodified theorems.

### Original RH: empty comparison obligations

[Source-pinned comparison audit](docs/rh-original-placeholders.md):
two comparison certificates are provably fieldless and inhabited regardless
of the comparison inputs. Their producer and first consumers discard the
relevant hypotheses. Reproduce with
`python rh_placeholder_witness.py --git /path/to/original.git`.
This establishes local vacuity, not invalidity of the terminal theorem.

### Condensed RH: elaborated dependency graph

[Root graph audit](docs/rh-root-graph.md) distinguishes type, body and
metadata references and fails closed on incomplete dependency evidence.

[Condensed RH analytic frontier](docs/rh-condensed-analytic-frontier.md):
independent prime-remainder transform algebra, residue-sign derivation,
modulus class and exponent checks against pinned source. The explicit
negative-residue counterexample applies only if an actual hypothesis is
removed; no refutation of the unmodified bridge is claimed.

[Condensed RH mixed-Gram frontier](docs/rh-condensed-gram-frontier.md):
exact algebraic number arithmetic exposes the false commuting-conjugation
shortcut, then verifies that the pinned source uses a valid mixed Gram
identity instead. This is a targeted negative result, not a refutation.

## Licence

**All rights reserved.** You may run this repository for non-commercial scientific review,
verification and replication, and publish what you find, including criticism. Any other use,
including commercial use and redistribution, needs the author's written permission, and no patent
licence is granted. The [LICENSE](LICENSE) has the full terms. It is a custom licence that legal
counsel has not yet reviewed.

Third-party material and works published elsewhere keep their own licences.
