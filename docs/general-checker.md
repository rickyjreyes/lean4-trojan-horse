# General checker

The checker is a read-only, commit-pinned screening tool for any Lean repository. It does not execute upstream build scripts or equate search hits with proof invalidity. E01–E15 refer to the repository taxonomy (not the earlier manuscript's numbering).

## Run

```sh
python general_checker.py scan /path/to/local/checkout --revision HEAD --output audit-results/local.json
python general_checker.py scan /path/to/local/checkout --revision HEAD --baseline HEAD~1 --output audit-results/history.json
python general_checker.py all --registry targets.json --cache .audit-cache --output audit-results
```

The last command resolves each mapped public GitHub repository's HEAD to an immutable commit (or fetches an explicitly specified full SHA), scans every regular tracked Lean blob, and saves repository evidence and per-claim views. It fetches into bare Git repositories without checkout, submodule execution, or Lake builds. Shared revisions are scanned once per run. All named targets including unmapped ones produce a receipt. A nonzero exit (2) means incomplete inventory or unavailable sources. Unmapped records need source URLs; repository-wide groupings need validated terminal theorem mappings. Do not present repository-level counts as counts of defects in a specific proof.

## Evidence

- Immutable commit, exact path, Git blob ID, SHA-256, scanned bytes and lines.
- Candidate identifier, category, detector, source excerpt, line/column and declaration hint.
- Explicit errors, symlinks, submodules, Git LFS and size omissions (64 MiB per blob default).
- Historical declaration fingerprints for changed types and bodies, not proofs of equivalence.
- Claim grouping by path prefix; repeated candidate IDs make shared observations deduplicable.

## Detection coverage

E01 constant predicates; E02 recursive/partial constructs; E03 direct assumption/projection hints; E04 vacuity and false elimination; E05 trivial propositions and historical statement changes; E06 constant/identity functions; E07 axiom declarations; E08 admissions; E09 classical choice/model substitution hints; E10 degenerate types; E11 trivial model fields; E12 quantifier/resource candidates; E13 equivalence bridges; E14 default/unreachable branches; E15 trust mechanisms and options. These are **heuristic candidates** with potentially substantial false positives and false negatives. Some categories cannot be inferred from syntax. In particular recursive definitions, choice, equivalences, Unit, True, and sorry in challenge specifications can be legitimate. The scanner's approximate lexer and declaration boundaries are not Lean elaboration.

## Remaining semantic verification

The scanner does not independently compile, replay the kernel, enumerate elaborated dependencies, compare a frozen external mathematical specification or establish malicious intent. All confirmed headline defect counts remain null. To promote a candidate, independently validate the specification, resolve the actual terminal declaration and its transitive type/value dependencies in a credential-free sandbox, demonstrate a mismatch or unapproved axiom, and record a countermodel or other evidence. The checker does not implement these steps. No claims from the author's research are in the registry.

Large source repositories can require significant disk and memory; process claims in a smaller registry if necessary. Never run upstream Lean metaprograms in an environment containing credentials. Do not use reports as a certificate of mathematical correctness.
