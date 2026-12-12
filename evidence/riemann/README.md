# Original Riemann hypothesis: priority forensic audit

Audit date: 2026-12-04. **Status: suspended, full semantic audit incomplete.**

## Primary evidence

The original-proof preservation mirror is fixed at [dfb571ff830b527224f1af09b00c7cccfc3b7ab3](https://github.com/homeowmorphism/riemann-hypothesis-original/tree/dfb571ff830b527224f1af09b00c7cccfc3b7ab3). The frozen submission uses Lean 4.33.1 and Mathlib 0df444a360eaa60ab8c11dca51a86af692955474. The mirror also contains verification infrastructure not part of the original submission.

- [Direct source inspection](original-source-route.json): 12 files, 2,588 line entries (includes terminal empty entries), 50 matching lines containing a literal constant Boolean/Prop lambda. The selected files are a targeted cohort, not a random sample or a complete census.
- [Published compiled-dependency evidence](published-kernel-data.json): source and blob identifiers for the Rosetta and Shore datasets; per-theorem counts; reconstructed tables and recounts. These are external compiled-dependency data, not a new local Lean execution.
- [Full frozen-source run](https://github.com/rickyjreyes/lean4-trojan-horse/actions/runs/47442524338): exact Git source census and signature screening; at the time of this report the fetch passed and scanning was running.
- [Original upstream verification description](https://github.com/homeowmorphism/riemann-hypothesis-original/blob/dfb571ff830b527224f1af09b00c7cccfc3b7ab3/README.md).

## Falsification findings

| Finding | Evidence | Disposition |
|---|---|---|
| E01: universally satisfied geometry predicate | OverIx.lean:19; literal True | Confirmed local property |
| E01: geometry structure fields with constant truth | Inhabited.lean:241–306; 15 distinct literal-True lambda assignment lines | Confirmed local properties; mathematical roles unresolved |
| E09: degenerate geometry model | Inhabited.lean:829–861; divXFl uses geoDegenerate, zero degrees and zero map | Confirmed implementation choice; equivalence to intended nondegenerate model not demonstrated |
| E10: weak interface selected by source route | SiegelEisensteinSecondTermHypotheses.lean:60,63,67 uses geoCl anyGeometry | Direct source references confirmed; published value-dependency graph reaches anyGeometry |
| E10: retained obligations | OverIx.lean:44–47 (LamAre); LiftLambdaBound.lean:60–61 (CovolumeBoundOfX) | Cannot infer that all obligations are trivial |
| Unused premises | TupPinsOfMuIsW.lean:211–213, divEx_of_ox ignores three mathematical premise arguments | Confirmed source behavior; stronger result can make premises redundant; not by itself invalid |

The independent Rosetta report (source revision 40e56bab026552e089d7afcfeff08d2defb9c005) locates the same predicate eight value edges from RH and reports it is reached by all five terminal theorems. It reports that the strong geoOf, IsGeoOf and HasTrueSurf constants are not reached. The preserved original mirror's source files were directly inspected, but equivalence of whole compiled environments across revisions was not independently established.

The original proof's terminal RH statement is the Mathlib RiemannHypothesis proposition. A valid proof of that fixed proposition cannot be rejected merely because it refers to a weaker auxiliary interface. To demonstrate semantic contradiction, establish a required independent mathematical property P, provide a concrete admissible witness satisfying the formal interface but violating P, and show why the missing property is indispensable to the claimed theorem rather than restored or bypassed by a valid stronger argument.

## Counts from published compiled data (not our own rebuild)

| Terminal theorem | Reachable kernel constants | Project declarations |
|---|---:|---:|
| riemannHypothesis | 1,484,705 | 804,891 |
| riemannZeta_eq_zero_re | 1,484,707 | 804,892 |
| LFunction_ne_zero_of_half_lt_re | 1,484,697 | 804,889 |
| LFunction_eq_zero_re | 1,484,710 | 804,899 |
| LFunction_eq_zero_re_of_isPrimitive | 1,484,700 | 804,892 |

Shore's published relevance analysis reports 101,663 removable propositional binder positions in 67,238 constants. We independently recounted the two published dropped-declaration tables: 965 rows totaling 5,659 source lines, and 2,824 rows totaling 27,255 source lines when dead lets are additionally removed. The rows are not confirmed semantic failures, and cannot be summed with the source matches.

## Required remaining work

A full original-proof cache needs approximately 105 GB free according to the upstream mirror; a fresh independent build may need roughly 1 TB temporary storage. The current local execution environment has approximately 30 GB available, no Lean toolchain and no direct GitHub network access. Full independent elaboration and kernel replay are therefore outstanding. The GitHub source-scan workflow does not execute upstream code. The integrated Lean-native inspector is available under lean/TrojanAudit.lean for isolated execution against a fully built target with its matching toolchain. No confirmed invalid headline theorem has been established in this audit.

## Additional proof-value path evidence

See [five verified original-source value chains](value-chain-audit.md) for the direct compiled-dependency paths and the stronger surface-contract separation. These findings establish reachability and local degeneracy, not an invalid RH inference.
