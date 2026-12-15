# RH verification closure | Original archive

**Finding.** No consequential substitution in the final RH statement or invalid necessary inference established. The verifier cannot certify unrestricted correspondence of all intermediate mathematics. Several local contracts fail or impose no condition. Under the usual soundness assumptions, a checked derivation of the independently identified Mathlib proposition remains a derivation of that proposition even if an auxiliary model has a misleading name.

[Mathematical derivations](rh-closure-math.md) · [Source identities and route](../evidence/rh-closure/pins.json) · [Executed results](../evidence/rh-closure/result.json) · [Historical reconciliation](rh-closure-history.md) · [Original gate](../evidence/rh-closure/gate.json)

## What has been checked

The target is the [published archive](https://github.com/homeowmorphism/riemann-hypothesis-original/tree/40e56bab026552e089d7afcfeff08d2defb9c005). Its toolchain is Lean 4.33.1 and its manifest pins Mathlib 0df444a360eaa60ab8c11dca51a86af692955474. These are distinct from the condensed proof and its existing ledger. The 63 project source blobs in the new pin set agree individually between the preservation revision dfb571ff and the publication revision 40e56bab. This does not compare entire environments.

[Andrew Sutherland's original report](https://math.mit.edu/~drew/grh/) records a reproducible export, statement checks, standard axioms, Lean kernel checks, independent exported-proof checks by nanoda and con-leche, and module replay by lean4lean. The kernel checks a term against its type in its environment. A transitive axiom inventory bounds assumptions. A second checker tests the serialized derivation under its own implementation. Comparison to a frozen challenge tests the endpoint within the comparator's definition and environment policy. These are strong positive results. The trust assumptions include accurate extraction, correct checking and comparison, the chosen foundations and the fidelity of the reference itself.

The [existing gate](verification-gate.md) aggregates review records. We executed it against a new original-archive ledger. Four reported passes are preserved. Formal, adversarial and human levels each return **unknown**, exit 2, because independent review receipts meeting this repository's criteria were not supplied. This does not reverse the published checks. The gate does not discover a missing mathematical contract merely by validating review metadata.

### Coverage by mathematical obligation

| Region | Independently examined here | Boundary |
|---|---|---|
| Terminal RH | Zeta identification via uniqueness, exact exclusions, reduction to right nonvanishing | Assumes Mathlib analytic facts and sound interpretation |
| Mollifier and Möbius | Finite identity, support, low cancellation, tail, detection and dyadic selection | No new elaboration or numerical rescan |
| Character pairs and quadratic twists | Period bound, distinctness, Gram estimate, CRT conductor, fixed and varying cofactor transfers | Higher geometric twists and remote consumers incomplete |
| Zero density | Independent divisor-square proof of the character count, including uniform constants and the stage exponent | Mean square, prime supply, box and subsequent selection incomplete |
| Burgess | Identified elementary substitute sufficient for the explicit estimates | Global use and equivalent formulations unknown |
| Selmer | Finite row conversion and summation in the displayed inequality | Full cohomological comparison, indexing and necessary terminal use open |
| Geometry and comparison | Three archived witness receipts reproduced, empty-family objection narrowed by existential projection | Faithfulness of retained arithmetic and every consumer open |

These are selected obligations, not a random sample. **0 of 7 requested regions has a complete independent mathematical certificate here.** The entire corpus has no enumerated set of intended contracts, so there is no valid percentage of mathematics certified. Twenty of twenty steps in the proposed analytic route have pinned source references. The ten named inputs/functions of the density assembly agree in source and the historical display. No new elaborated graph or kernel replay was obtained.

### Why unrestricted closure does not follow

Let a validator observe a finite set S of values of an unrestricted predicate on the naturals. Choose k outside S and toggle its value only there. Both predicates give identical observations and differ extensionally. This proves incompleteness for those probes, not for a checker given a universal equivalence proof. More basically, the same formal file can be accompanied by two different intended specifications, such as diagonal degree and ordinary mixed intersection. Without independent specification input, the formal file alone cannot distinguish the two judgments.

For specified data, require pointwise transport of operations, domains and witnesses under an explicit identification. For propositions compare both directions under matched premises and inspect what is quantified. Equivalence between two closed already-proved propositions by ignoring both arguments is not evidence that their objects correspond. A necessary condition for a claim of discrepancy is an independently justified stronger contract. A necessary condition for terminal consequence is showing where it is required and cannot be bypassed. Neither a path nor a graph cut proves this. Proof irrelevance identifies proofs of the same proposition. It does not erase the mathematical force of the proposition, and existential information can be used to prove another proposition.

## Class-by-class disposition

Scope is the [Reyes taxonomy](taxonomy.md). An exclusion in this table applies only to the stated test. No row certifies every use across the archive.

| ID | What can be excluded or demonstrated | What remains open |
|---|---|---|
| E01 universal predicate | anyGeometry and two empty certificate implications are locally vacuous | Necessity of the proposed stronger predicates |
| E02 assumed conclusion | RH header contains no assumed RH. Its antecedents describe individual zeros | Equivalence of hidden premises to advertised conclusions throughout |
| E03 unsupported axiom | Reported complete root inventory excludes extra reachable axioms including sorryAx under trusted extraction | Independent local replay, unused declarations outside root |
| E04 indirect circularity | A checked well-founded derivation with allowed axioms excludes illicit logical self-justification under soundness | Circular exposition or redundant reformulation under changed names |
| E05 vacuous domain | Empty provisional surfaces separated from HasTrueSurf. Empty family excluded under the specific design premises | Other family indices and existence premises |
| E06 inconsistent hypotheses | No contradiction needed in the independent count. An impossible local hypothesis can legitimately discharge an implication | Joint realizability of all asserted models and literature inputs |
| E07 definition weakening | Zeta fixed on the punctured plane by series and continuation. Local geometric weakening demonstrated | Other objects without independent characterizations |
| E08 quantifier drift | Count uses one zero per character and a uniform constant. Different blocks are allowed | Simultaneous witnesses in other families |
| E09 model substitution | Mixed intersection and negative-degree nef examples reproduce | Required preservation for every actual use |
| E10 hidden obligation | Row finiteness and variable-cofactor injectivity explicit. Two comparison fields carry no comparison data | Actual trace, PhtCmp, local/global ties and provenance |
| E11 verifier co-modification | Independent implementations and frozen comparison reduce shared implementation risk | Full independence of inputs, extraction and review. Issue #24 stays open |
| E12 reporting inflation | Gate keeps reported and reviewed statuses separate. Denominators corrected below | Historical completeness and provenance outside recovered records |
| E13 repair without closure | Distinct archive pins prevent transferring results from the rewrite | Each repair needs the affected contract and consumer checks on its own revision |

Additional independent checks concern arithmetic conventions, aggregation losing multiplicity, mismatched identity across namespaces, incomplete multi-part specifications, distinguishability under relabelling, truncated evidence and selection bias. These may cross several E classes. The [history and research ledger](rh-closure-history.md) gives controls and sources. No claim of intentional deception.

## Reproduce

From repository root, with Python 3.10+ and access to the pinned GitHub objects, use an empty scratch directory.

~~~sh
python rh_closure.py /tmp/rh-source --fetch > /tmp/rh-result.json
diff -u evidence/rh-closure/result.json /tmp/rh-result.json
python rh_closure.py /tmp/rh-published --fetch --published > /tmp/rh-published.json
diff -u /tmp/rh-result.json /tmp/rh-published.json
python -m unittest discover -s tests -p test_rh_closure.py -v
python verification_gate.py evidence/rh-closure/original.json --json > /tmp/rh-gate.json
diff -u evidence/rh-closure/gate.json /tmp/rh-gate.json
~~~

Local execution used connector-supplied snapshot bytes and a separate publication blob-ID check. The optional network downloader was not exercised. Replay hashes the Git blob including header, verifies manually selected source positions and re-counts labels and control outcomes. It never executes fetched code. A changed or missing input prevents a result. The route has no general Lean parser. Earlier source witness commands and receipt IDs are in the history ledger. In an already built original project the family driver can be attempted with `lake env lean /absolute/path/to/evidence/rh-closure/Family.lean`. This environment lacked Lean and had about 19 GiB free, below the original cache requirement. The family driver is not included in any pass count.
