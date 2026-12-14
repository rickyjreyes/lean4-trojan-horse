# Capability comparison

Evidence grades distinguish primary-source review, external label recount and execution. None of the eight methods was independently rerun end to end. The comparison identifies what a result can establish, not an empirical ranking.

| Method and source | Evidence and operation | What is not established |
|---|---|---|
| [Faults in Our Formal Benchmarking](https://arxiv.org/abs/2606.29493), [ATP](results/atp.json) | Authors report 4,833 findings, 398 mechanically certified, across five benchmarks. ATP documents contextual guard reasoning; 34/34 tool sources screened here, not executed. | Not 4,833 invalid proofs. Neither our screen of the checker nor a guard check verifies informal fidelity. |
| [Math Commons](results/commons.json) | README: verification, validation and assumption vetting; forward correspondence and backward dependency review. | Process, not independent proof of each interpretation. |
| [LeanTrail](https://arxiv.org/abs/2610.35926) | Paper abstract: retrieve item matches, judge alignment by model, separately traverse dependencies. | Retrieval can omit matches; alignment is not a formal equivalence proof. |
| [Ground False](https://openreview.net/forum?id=l0dHSybfie), [ProofNet-Verified](results/proof.json) | Authors' repository: 205/367 and 103/367 for distinct versions. First count reproduced from classifications; second not reproduced. | Not a base rate for major proofs. No independent rejudgment of all 367. |
| [Faithfulness Gap](https://pmlrbd.github.io/BPF/) | Authors' project table reports BPF + CPG detection 89.6% at 3% FPR, 2,183 pairs, 47% drift reduction. | Different tasks and budgets. Finite probes do not certify every statement. Not reproduced. |
| [Reward-Oracle MCTS](https://arxiv.org/abs/2608.28639) | Primary manuscript inaccessible in this run. Purported axiom audit retained as a lead only. | No attribution, statistics or performance claims accepted on secondary evidence. |
| [Conjectures.io](results/conj.json) | Pinned README describes a task commitment and Lean submission validator, optional manual reward review. | Does not substantiate the earlier characterization as independent multi-model mathematical alignment. |
| [LLMs Gaming Verifiers](https://arxiv.org/abs/2604.15149) | Primary abstract concerns induced logical rules versus enumerated labels. | Not an experiment on RH or an estimate of Lean error rates. |

A fair comparison requires identical frozen inputs, definitions of errors, resource budgets, denominators and abstention policy. The external reference comparison uses corrected answers and must not be ranked against blind detectors.
