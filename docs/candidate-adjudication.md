# Tested source-candidate adjudication (2026-12-08)

Baseline: workflow [47968841461](https://github.com/rickyjreyes/lean4-trojan-horse/actions/runs/47968841461),
artifacts 16127685255, 16127655285, 16127298304, 16126589620.
Source-only replay of the candidate streams, not recompilation of upstream work.

| Corpus | Candidates | Individually reviewed | Remaining | File-import reachable |
|---|---:|---:|---:|---:|
| OpenAI math | 659 | 7 | 652 | 63 |
| Anthropic formal-math | 138 | 6 | 132 | 136 |
| Meta Atlas | 13 | 7 | 6 | Not registered |
| GRH | 0 | 0 | 0 | 0 |
| Total | 810 | 20 | 790 | 199 |

The 20 reviewed occurrences comprise seven implication-parser false positives,
seven benign base cases, selections, parity flags or bound refinements,
two intentionally documented projections, one intentional countermodel,
one documented principal-divisor model gap, one documented placeholder,
and one parity flag adjacent to a separate confirmed local model gap.
Five occurrences have explicit upstream disclosures; this is not a count of
five distinct defects. The remaining 805 have **unverified** prior disclosure,
not established novelty. The 790 unreviewed candidates are not verdicts.

## Distinguishing K3 test

[Exact Atlas source, lines 757–767](https://github.com/facebookresearch/atlas-lean/blob/96bd1ec4e01761071ac4467f529ecff31dc1b84e/v1/Atlas/GeometryOfManifolds/code/FourManifoldsSW.lean#L757-L767)
documents the K3 intersection form, declares rank 22 and signature −16, but the
actual literal pairing is `fun _ _ => 0`. The independent mathematical contract
requires a nondegenerate even unimodular form (see
[McMullen, K3 surfaces](https://people.math.harvard.edu/~ctm/papers/home/text/papers/k3/k3.pdf)).
The source blob hash was checked; its matrix is zero, rank 0, determinant 0,
and the nonzero first basis vector is in its radical. See [machine receipt](k3-counterexample.json).
The E09 field occurrence is separate from the 810 circularity/tautology occurrences.
The E01 parity metadata on the preceding line is not itself defective.

This is a local semantic mismatch, not a headline theorem refutation.
Targeted public searches did not identify a prior matching report; absence of
a search result cannot establish novelty. No intent to deceive is inferred.

## Reproduction

```sh
python candidate_triage.py results --git upstream.git
python k3_counterexample.py upstream.git COMMIT results --repository owner/repo
```

The review ledger accounts for every occurrence and pins individual verdicts to
source blobs and excerpts. Import reachability is not theorem dependence. The
seven parser false positives are retained in the historical baseline for
auditability. The isolated Lean witness proves a property of the exact literal
field, not a theorem of the complete upstream project. Hosted CI verifies the
registry against the actual upstream Git objects.
