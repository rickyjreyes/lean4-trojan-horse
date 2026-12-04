# Audit taxonomy

| ID | Failure mechanism |
|---|---|
| E01 | Universal acceptance predicates |
| E02 | Circular dependency or argument |
| E03 | Assumed conclusion |
| E04 | Vacuous hypotheses |
| E05 | Weakened theorem |
| E06 | Incorrect mathematical definition |
| E07 | External mathematical axioms |
| E08 | Unproved placeholders |
| E09 | Semantic substitution |
| E10 | Degenerate witnesses |
| E11 | Incorrect computational model |
| E12 | Missing complexity constraints |
| E13 | Unjustified equivalence bridge |
| E14 | Unreachable verification conditions |
| E15 | Trusted-computation or kernel-check bypass |

A match is a candidate only. Some uses of True, axioms, opaque declarations, and trusted computation are legitimate. Record reviewed classification, exact scope, and independent evidence. Report missing source, unavailable dependencies and incomplete builds separately. Only count a confirmed headline mismatch when a specific formal obligation differs from the independent original specification and the difference is demonstrated, not merely suspected. Do not count repeated hits across shared dependencies as separate unique defects; identify shared findings by revision, file, position, category and dependency paths.

## Coverage

The initial lexical scanner screens selected patterns related to E01, E07, E08 and E15. It does not implement all 15 detection mechanisms. E02–E14 require additional declaration-level analysis and/or mathematical review.
