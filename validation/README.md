# External validation first: can source warnings identify inaccurate mathematics?

Richard J. Reyes research portfolio | Interim reproducibility report | P0 #5, #6, #7

**Decision: do not use a clean source scan as a mathematical assurance gate.**
No portfolio reclassification, automatic correction, independent replication of a principal proof, or release of #24 is authorized by these results. No quarantined code or results were used. Results are conditional on public labels and Git object integrity.

## Design

We froze the lexical implementation from a45b6e6317dc03ff5859af95d4f81c30a1dfc415.
Our two distinct units are original ProofNet 4.28 statements and tracked Lean files. A signal means at least one scan_text match, not a mathematical diagnosis. The benchmarks are purposive, not a size ranking, probability sample, or blinded trial. Neither selection nor adjudication was independently reviewed here.

### Experiment 1: external labels, all 367 rows

[Data and results](results/proof.json) include digests and exact positive prediction indices.
We joined the original 4.28 JSONL by index to the authors' error taxonomy, not to a model-generated label. There are 162 faithful, 54 weaker, 75 stronger, 66 incomparable, nine ambiguous and one erroneous informal prompt. We include the last ten in the published broad error endpoint, **not** as confirmed Lean defects. Of 205 flagged by the authors, 98 are marked true, 106 false, one independent. We recounted labels, not their proofs.

| Any signal as classifier | TP | FP | TN | FN | Precision | Recall | Specificity | FPR | FNR |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Original formal_stmt |205|162|0|0|55.86%|100%|0%|100%|0%|
| Remove terminal proof stub |0|0|162|205|undefined|0%|100%|0%|100%|
| Corrected-reference text difference |202|8|154|3|96.19%|98.54%|95.06%|4.94%|1.46%|

All methods returned outputs for 367/367. The first two have balanced accuracy 50%: each predicts one class only. Excluding the ten informal cases still leaves 195/195 formal discrepancies missed by source-only screening without stubs. No performance estimate for the semantic checker follows. The scanner is intended for candidate generation, not this classification task.

The third row **uses the answer key**, comparing whitespace tokens before the first proof delimiter in aligned original and corrected 4.28 records. This is a textual heuristic, not Lean parsing, and is not a deployable independent detector. Its misses (131, 342, 349) are all labeled ambiguous prose. Faithful edits at 1, 6, 28, 42, 64, 92, 188 and 241 explain the eight alerts on negative labels. No significance or transfer to RH is inferred.

### Mathematical adjudication and repair

[Three source-bound mathematical development cases](CONTRACTS.md) use the original statements only, independently of the answer-assisted comparison.

* **29, Dummit–Foote 1.1.5.** The exercise fixes multiplication on residues modulo n > 1. The original asserts that the carrier admits no group structure. Addition modulo n gives one, with identity 0 and inverse −x, so that statement is false. With multiplication, 0 has no inverse because 0y = 0 ≠ 1. Thus the corrected inverse obstruction is true and sufficient since the standard product is associative with unit 1. A general carrier-level rejection would be wrong. The Python regression checks n=2,…,16. [ResidueContract.lean](ResidueContract.lean) separately models the two-element distinction, not the original Mathlib text. Both dataset entries are exercises, not accepted false proofs.
* **9, Artin 10.4.6.** Within the commutative-ring interpretation, the extra no-zero-divisors hypothesis excludes e.g. integers mod 6. For x in both ideals, x² belongs to IJ by the definition of ideal product, so its image squares to zero without that hypothesis. Removing the restriction is mathematically justified. This does not settle conventions for noncommutative rings.

The nonimplication is elementary: a proof of P cannot by itself certify an arbitrary association of P with a separately advertised Q. Take P to be existence of a group law on two elements and Q to be invertibility of every element for Boolean AND with unit true. P holds by XOR, Q fails at false. Conversely, for a fixed faithfully specified Q, an accepted derivation of Q in a sound theory suffices; irrelevant intermediate constructions do not invalidate it. Semantic mismatch, failed proof and intent are distinct questions.

### Experiment 2: source coverage

Read [the case matrix](CASES.md) with [pins](pins.json) and [receipts](results/). A source census covers tracked Lean blobs only, not fetched packages, generated files, expanded archives, elaborated terms or proof dependencies. Blank detections are not clearance. Zero files means metadata only. Incomplete collections are diagnostic, never extrapolated. Toolchain strings and manifest hashes are included where acquired; dependency builds and independent identity checks remain outstanding.

### Reproduction

From this repository, Python 3.12, no third-party Python packages:

    python -m unittest discover -s tests -p 'test_external_validation.py'
    python replay_external.py proof /path/to/ProofNet-Verified
    python replay_external.py original /path/to/riemann-hypothesis-original
    python replay_external.py pfr /path/to/pfr
    (cd lean && lean ../validation/ResidueContract.lean)

Use a local Git object store containing the listed commit for each key. No upstream working tree or build is needed. Replay checks the tree, full tracked path set where claimed, content and regenerated receipt. For raw exports arranged as DATA/key/path, use python external_validation.py DATA OUT key. Only replay binds exports to Git. Never overwrite frozen results for a changed detector. Lean execution is separate from Python tests.

### Unresolved gates

1. #24: retain quarantine and merge hold. Require independent module identity and import resolution, complete type/body traversal, explicit unknowns on omissions, matching independent closure and replay receipts. A text match is not this validation.
2. #5: freeze a fresh independently reviewed held-out set before tuning. Include disclosed placeholders as context controls, genuine mismatches and equivalent rewrites. Score unknowns separately and require paired before/after comparisons on identical inputs.
3. #6–7: freeze independent specifications and primary references, obtain full sources, check elaborated types and axioms and record argument relevance for each root. Require a distinguishing mathematical witness or a verified transport. No confirmed invalid headline proof, no probability estimate.
4. #9–10: independent rerun, resource scaling and peer adjudication precede final publication. Reject automated repairs until new statements, original contracts and downstream dependencies are checked together. Portfolio status: **not evaluated**.

[Related work and comparison limits](METHODS.md)
