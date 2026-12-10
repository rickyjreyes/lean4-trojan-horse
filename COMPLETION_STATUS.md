# December 10 empirical update — Richard J. Reyes

This update advances issues #3–#10 without declaring scientific closure.

| Issue | Evidence and remaining gate |
|---|---|
| 3 | Bounded traversal from PR #11; replay now rejects wrong theorem roots. Full external proof-body coverage remains unknown. |
| 4 | Eight structural development signals detected, five unknown in hosted run 48622678328. New independent synthetic contracts cover E08/E09; E11–E13 still require verifier, reporting and repair history. |
| 5 | Contract-level confusion counts include unknowns, distinct from scanner signal hits. Synthetic fixtures are not a held-out external benchmark. |
| 6 | 443 target-root registrations in 16 configurations (not necessarily unique or accepted). No new independent external kernel replay. |
| 7 | Source-anchored counterexample to Atlas normalization statement; disclosed admission, not an accepted-proof substitution. Existing K3 witness retained. |
| 8 | Pinned-tree census covers original 11 revisions and added GRH revision. Global blob deduplication; separate source-read and acceptance coverage. Full historical discovery remains open. |
| 9 | Reproducible read-only source witness and metadata census; root-bound replay receipt. Upstream kernel replay and independent reviewer infrastructure remain open. |
| 10 | Empirical report updated; final paper conclusions await independent accepted-proof evidence. |

## External mathematical counterexample

The pinned Atlas theorem `AlgebraicEquivalence.factorization_through_normalization`
claims an isomorphism as a factor of any nonconstant map through a finite
normalization. Take the identity normalization of the complex projective line
and the map [X:Y] -> [X²:Y²]. It is nonconstant and dominant but maps [1:1]
and [-1:1] to the same point. Thus the factor cannot be an isomorphism.
The source is an admitted placeholder (`by sorry`), so this is a false
source-level statement, not proof of a Lean kernel error, accepted AI proof
failure, or intent. The mathematical argument is independent of the
finite witness computation; no formal upstream transport has been checked.

[Exact source](https://github.com/facebookresearch/atlas-lean/blob/96bd1ec4e01761071ac4467f529ecff31dc1b84e/v1/Atlas/AlgebraicGeometryI/code/AlgebraicEquivalence.lean)
and [pinned receipt](external-normalization-witness.json).

## Reproducibility

- `python -m unittest discover -s tests -v`
- `python corpus_census.py census-results` (network access, no upstream execution).
- `python external_source_witness.py atlas.git source-witness.json` (read-only pinned Git object).
- `python contract_benchmark.py lean/contract.log` (after pinned Lean fixture build).
- `python bounded_replay.py --root NAME OUTPUT -- COMMAND ...` (only inside an independently isolated environment).

A successful source census does not count as a scan, accepted-proof audit,
or semantic verification. Report incomplete trees and missing root evidence
as unknown, not zero defects. No author-owned research in primary evidence.

## Hosted empirical receipts

- [Pinned census run 48626585136](https://github.com/rickyjreyes/lean4-trojan-horse/actions/runs/48626585136), head a296752b: 12/12 revision trees complete; 692,919 Lean paths, 691,164 regular paths, 1,755 nonregular paths, 642,723 globally unique regular blobs. Inventory SHA-256: `38762344d30b79e980869f8c97374edb8187b310b6af9cd1ac7d9cb378e42870`. This is metadata, not source coverage.
- [Contract and external source witness run 48626604563](https://github.com/rickyjreyes/lean4-trojan-horse/actions/runs/48626604563), head b620fe5: 61 Python tests passed; two true positives, two true negatives, zero false positives/negatives/unknowns on four synthetic contract fixtures. Both distinguishing certificates passed dependency policy. Pinned external source witness replay succeeded. No accepted-proof headline defect inferred.


### Replay and procedural evidence hardening

The bounded replay now refuses an empty audit stream as a complete structural
review, rejects empty or duplicate expected-root manifests, and records the
command, working directory and expected roots. The census summary explicitly
accounts for nonregular Lean paths. Synthetic procedural controls for E11–E13
exercise positive, negative and missing-evidence cases; these classify supplied
evidence, not intent, and are not independently adjudicated external cases.

Local Python suite: 66 tests passed. Independent external Lean replay, held-out
accuracy, verified accepted-AI provenance, and manuscript empirical closure
remain outstanding. No issue is closed solely on these changes.
