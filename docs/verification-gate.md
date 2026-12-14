# Verification evidence gate

A successful check has a scope. **Uninvestigated is not passed. A reported
pass is not an independently reviewed pass.** Neither missing evidence nor a
local semantic mismatch is a disproof of a theorem.

The gate separates three assurance levels:

- **Formal verification evidence:** successful compilation, exact statement
  equivalence to an independently frozen reference, permitted axiom closure,
  separately implemented kernel replay, and verifier/reference independence.
- **Adversarial semantic assurance:** the formal-evidence gates plus complete
  elaborated theorem-root dependency coverage, poisoned negative and valid
  positive controls run against the exact pipeline, and adjudication of all
  in-scope consequential candidates.
- **Human audit:** complete mathematical exposition, documented expert review,
  and distributed review coverage. This is separate from formal derivability;
  human readability is not a condition for a sound kernel proof to be valid.

These are repository policy levels, not a universal definition of proof or a
claim that a different audit is invalid. The gate tracks evidence supplied to
this repository, rather than declaring what did or did not occur elsewhere.

## Inspect the pinned RH assessment

```sh
python verification_gate.py evidence/verification/rh-condensed.json
python verification_gate.py evidence/verification/rh-condensed.json --json
python verification_gate.py evidence/verification/rh-condensed.json --require adversarial
```

`--require formal`, `--require adversarial`, and `--require human` use exit 0
for a passed level, 1 for an adjudicated failed criterion, 2 for unresolved or
conflicting evidence. Without `--require` the tool reports the state without
failing CI merely because an external proof audit is incomplete. Malformed or
mismatched evidence is rejected, not recorded as a pass.

The initial RH ledger is scoped to the `rh-condensed` revision in
`corpus/semantic-targets.json` and to `riemannHypothesis`, not the original
17-million-line archive or all GRH statements. It records checked upstream
configuration and a selected snapshot of actual GitHub job metadata; the
ledger extracts individual step outcomes from the snapshot. That particular
push job was green but skipped the build and axiom-check steps. It may depend
on a preceding successful merge-queue build, and does not establish that
compilation failed. Comparator configuration enables nanoda and identifies the
reference statement; configuration is not a successful external replay receipt.
No independent full replay or final mathematical verdict is claimed here.

## Evidence format and trust boundary

Create one ledger per exact theorem root and candidate/reference revision.
The `pin` contains repository, commit, project, root, toolchain, reference
commit and reference statement. `checks` can contain entries for the criterion
IDs defined in `verification_gate.py`. Omitted checks are `unknown`.

- `reported`: an array of scoped external assertions or configuration
  observations with `outcome`, `source`, `scope`, and `note`. Even `pass` here
  cannot promote the independent status.
- `reported_ci`: an array of selected job metadata snapshots, each specifying
  `artifact` (path relative to ledger), `sha256`, `source` (exact job URL),
  `step` (exact step name), and optional `note`. The reader checks the hash,
  repository, revision, URL and step uniqueness. A skipped step stays skipped.
- `reviews`: independent, explicitly adjudicated evidence. Each item has a
  copy of the exact `pin`, `criterion`, `outcome` (`pass` or `fail`), `reviewer`,
  `method`, `scope`, `rationale`, `independent_of_candidate: true`, `artifact`
  (relative evidence file) and `sha256` (digest of that file).

The reviewed status becomes `pass` only if the independently authored ledger
contains a matching pass record with the required evidence fields and intact
artifact. Conflicting decisions remain `conflict`. A digest protects byte
identity, not authenticity or mathematical merit. The ledger and artifacts
must be written/reviewed outside the candidate's control: the tool does not
verify reviewer identity, validate the content of arbitrary attestations, or
replace independent replay. It never runs candidate code. A failed criterion
is a failed audit requirement, not automatically a fatal proof defect.

For an actual audit, attach the complete independently generated receipts from
`bounded_replay.py`, `external_receipts.py`, `semantic_report.py`, root candidate
adjudication, and external comparator/kernel runs as appropriate. A structural
receipt, source flag count, or baseline check against fake definitions cannot
stand in for a trusted-reference comparison or independent proof replay. Use
`examples/false-proofs/` as controls and add authentic frozen-statement controls
when running the exact target pipeline; do not call synthetic tests an upstream
proof exploit.

## Regression tests

```sh
python -m unittest discover -s tests -p test_verification_gate.py -v
```

The tests cover missing receipts, reported green results, scoped assurance
levels, conflicts, candidate-controlled reviews, wrong pins, changed/outside
artifacts, step-level skipped status, and fail-closed exit codes. They test the
evidence policy, not the truth of RH.
