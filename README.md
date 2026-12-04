# Lean4 Trojan Horse

Independent adversarial research into semantic integrity of AI-generated Lean 4 mathematical proofs. Companion repository for the Lean4 Trojan Horse paper.

**A kernel-checked proof is not automatically a faithful representation of the original mathematical claim.**

## Scope

Audit public AI-assisted mathematical claims, beginning with RH, GRH, VP versus VNP, ETH, lattice cryptography, Navier–Stokes, Euler, matrix multiplication, invariant subspaces, Smale's ninth problem, polynomial Hirsch, Hodge and individual Erdős problems. These are candidate targets, not endorsements of claimed solves. Keep this project independent of other research programs.

## Quick start

```sh
python3 -m unittest discover -s tests
python3 scan.py /path/to/pinned/checkout --claim-id C001 --output rh.json
python3 dashboard.py claims.json reports/
```

The scanner reports source locations, candidate counts, hashes, file and line coverage and Git revision. It is lexical triage, not semantic verification. It excludes .git, .lake and symlinks; dependencies must be audited separately. No upstream proof has yet been independently audited by this implementation.

## Evidence protocol

1. Register each claim and distinct proof variant with original publication, source, immutable commit, toolchain and terminal theorem.
2. Acquire the full source and dependencies, inventory files and record failures to retrieve.
3. Build in an isolated environment without credentials; record kernel replay and terminal axiom output.
4. Export elaborated declarations and transitive dependencies, including definitions and typeclass instances. This stage is not yet implemented.
5. Compare the formal theorem with an independently specified original mathematical claim, including its domain, quantifiers and resource model. Prove a bridge or exhibit a counterexample.
6. Classify hits as lexical candidates, benign, confirmed local defects, reachable defects, confirmed headline mismatches or unresolved. Do not infer a headline defect from a raw pattern match.
7. Publish counts per claim, exact code, file/line, immutable commit, dependency path, mathematical consequences and reproduction commands. Distinguish intentional deception from defects: intent requires independent evidence.
8. Reaudit changed revisions; preserve historical receipts.

See [audit taxonomy](docs/taxonomy.md), [claim registry](claims.json), and [finding template](finding-template.json).

## Status

Initial scaffold: lexical scanner, tests, claim registry, evidence schema and dashboard generator. Independent compilation, elaborated dependency analysis and semantic correspondence remain open. Unreviewed results are unknown, not zero.

## General checker

See [general checker documentation](docs/general-checker.md) for the revision-pinned, read-only audit of arbitrary repositories and the expanded [target registry](targets.json).

```sh
python general_checker.py all --registry targets.json --output audit-results
```

This performs source triage, not an independent proof certification. Unavailable sources and unreviewed claims stay explicitly unresolved.

## Theorem-rooted verification

The primary semantic inspection is [TrojanAudit.lean](lean/TrojanAudit.lean). See [the theorem-rooted checker guide](docs/semantic-checker.md) for running it in an isolated target build. Use `semantic_report.py` to validate and reconstruct dependency paths from its evidence stream. The lexical scan is only supplementary.
