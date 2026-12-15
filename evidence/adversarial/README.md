# Adversarial audit of the original RH construction

**No failure of a necessary RH inference was demonstrated.** The original source uses an intersection rule that fails mixed trilinearity even with all arguments nonzero. The identified consumers evaluate diagonals, on which the two models agree. The arithmetic case remains open at joint family construction, the global Selmer estimate and the supply of a single pair satisfying all analytic restrictions.

[Contract ledger](ledger.tsv) · [Executed results and hashes](receipt.json) · [Prior investigation](../../docs/rh-closure.md)

## Scope and results

This continues commit 4eeb60e. The comparison of the entire tracked src trees at [publication](https://github.com/homeowmorphism/riemann-hypothesis-original/tree/40e56bab026552e089d7afcfeff08d2defb9c005) and [preservation](https://github.com/homeowmorphism/riemann-hypothesis-original/tree/dfb571ff830b527224f1af09b00c7cccfc3b7ab3) returned one addition, src/Challenge.lean. No shared src file changed. The build environments are outside this comparison.

| Measure | Contracts |
|---|---:|
| Identified for this investigation | 22 |
| Examined | 22 |
| Adversarially tested | 22 |
| Independently reconstructed, including three separating arguments | 17 |
| VERIFIED | 14 |
| CONDITIONAL | 5 |
| UNRESOLVED | 0 |
| DISCREPANCY | 3 |
| INVALIDATED | 0 |

The units are the named mathematical obligations in the ledger. No total count of RH obligations is known here. Each row has a worked proof, counterexample or partial derivation and a test in its region's script. Testing includes controls on necessary projections of composite claims. The five conditional rows still have unresolved premises. The counts exclude the terminal theorem and earlier audits. A VERIFIED universal lemma proves what follows for every specified input. Its verdict never transfers to a separate assertion that such inputs exist. Published unconditional mathematical theorems are allowed as inputs and are identified explicitly in AR5.

| Contracts | Findings and remaining mathematical work |
|---|---|
| [AR1–AR5](arithmetic.md) | Frame ranks, word capacity, norm equivalence and short-interval prime supply have independent proofs. Matching levels occur in the construction. VWin, WClosed and the two-pass realization with RecAtG still need a joint proof. |
| [S1–S4](selmer.md) | Descent and coefficient scaling admit stronger equalities. The actual route uses tieSel2_rec. The normalized arithmetic bound, first block and all finiteness inputs remain conditional. |
| [Z1–Z2](analytic.md) | Finite Möbius inversion and a uniform bound on the product error give a detector without a pointwise limit assumption. |
| [T1–T2](twist.md) | Conductor selection works for active twists. The exceptional-character estimate and downstream analytic bounds for one simultaneous pair remain open. |
| [M1–M2](mink.md) | The rational bound is sharp prime by prime. The lattice denominator divides it for admissible data. |
| [G1–G3](geometry.md) | The filter is total, the mixed pairing fails and two comparison fields cannot distinguish inputs. Other requirements remain active. |
| [D1–D2](density.md) | The weighted orbit, share and cardinality bounds hold together. A separate sphere construction gives the second set at the required full-group density. |
| [L1–L2](landau.md) | Uniform tails and the analytic implication have independent derivations. The application requires the actual tied family on arbitrarily late windows. |

## Dependency and evidence limits

The linked notes give source paths from Main.lean:4 through explicit named arguments. The earlier [root routes](../rh-closure/pins.json) and the geometry manifests supply shared prefixes. The Selmer notes trace the consumer of hB separately from the unused wrapper. The external graph report cited in the geometry notes supplies additional reported reachability for G1–G3. Source paths and supplied proof arguments do not determine which values survive elaboration, projection or reduction. No new complete proof-term export, independent kernel replay or necessity certificate was obtained. No terminal significance is assigned solely from a source occurrence. The new Lean witness is uncompiled. The published cache instructions call for roughly 105 GB and this workspace has a 20 GB volume.

**Reassessment of earlier positive results.** The four reported successes in [original.json](../rh-closure/original.json) concern build, endpoint, axioms and kernel checks. Independent reproduction of each remains UNRESOLVED here. The historical local replay of GeoTiedPGraft and W1/W3/W4 elaborations likewise carry no mathematical verdict. The previous finite identity, detector and conductor arguments are superseded by Z1, Z2 and T1. The [previous character count](../../docs/rh-closure-math.md) and periodic substitute for Burgess are retained at their stated scopes. Applying them to the complete pair supply remains CONDITIONAL under T2. Earlier local row arithmetic and nonempty-index projections stay CONDITIONAL for S4 and AR4. The three source witness receipts were reproduced under G1–G3. Historical numerical checks, graph paths and condensed-rewrite results confer no original-archive verification. Any prior positive mathematical claim outside these rederived scopes is UNRESOLVED in this ledger.

## Replay

From the audit root, with Python 3.11+, Git and a separate checkout, run

~~~sh
git clone https://github.com/homeowmorphism/riemann-hypothesis-original.git ../rh
git -C ../rh checkout --detach dfb571ff830b527224f1af09b00c7cccfc3b7ab3
git -C ../rh fetch origin 40e56bab026552e089d7afcfeff08d2defb9c005
python evidence/adversarial/statements.py ../rh AR4 S4
python evidence/adversarial/replay.py ../rh > /tmp/rh-adversarial.json
diff -u evidence/adversarial/receipt.json /tmp/rh-adversarial.json
~~~

Omit IDs to extract all 46 source spans. Replays check pinned sources and independent Python models. The manual proofs and judgments require mathematical review. The numerical tolerances in the Landau tests are diagnostic. For an already built original checkout, run lake env lean with the absolute path of Geometry.lean from that checkout.
