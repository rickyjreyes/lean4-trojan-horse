# Historical definition comparison

All 64 entries in the nine historical comparator configurations have paired source excerpts at commit fd4aeeb2ee4fc729c18d98444fed42fd0529eeeb.

| Challenge | Pairs | Visible source disposition |
|---|---:|---|
| Brenier | 12 | Same visible formulas, binder renaming |
| DefocusingNLS | 3 | One identical; two changed proof fields, visible function preserved |
| EuclideanFiveColor | 1 | Same visible formula, binder renaming |
| KServer | 9 | Same visible formulas, binder renaming |
| LogspaceEquality | 20 | Identical extracted declarations ignoring whitespace |
| Naimark | 7 | Identical extracted declarations ignoring whitespace |
| OccupiedOverlap | 5 | Identical extracted declarations ignoring whitespace |
| Rokhlin | 4 | Identical extracted declarations ignoring whitespace |
| SpinAngle | 3 | Identical visible declarations |
| Total | 64 | No demonstrated source-body weakening in this cohort |

The excerpts are indentation-based source extraction, not an elaborated expression comparison. Imported definitions, local elaboration context, proof fields, compiler options and original paper correspondence remain outside this result. The two DefocusingNLS differences are documented in the receipt: sobolevProduct supplies a proof of membership where the reference uses sorry; schrodingerFlow simplifies proof fields while retaining the displayed multiplier. No claim of independent kernel verification or complete semantic equivalence is made. This cohort cannot be extrapolated to other proofs.
