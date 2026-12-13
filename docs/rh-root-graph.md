# Condensed RH: proof-value dependency frontier

Candidate: [f9db1db38bef7363accb37c41074459f41900a96](https://github.com/leanprover-community/riemann-hypothesis/tree/f9db1db38bef7363accb37c41074459f41900a96).
Mathlib: `31ce06eaadf4a200c0e1407c5f10953cf606b8f8`.

## Source review: Theorem C's local twist frontier

These are the exact candidate declarations reviewed, not alternate or mutated
statements. They narrow the search but do not certify the premises.

- [LiftVolumeHeight.lean](https://github.com/leanprover-community/riemann-hypothesis/blob/f9db1db38bef7363accb37c41074459f41900a96/src/New/OneLift/LiftVolumeHeight.lean#L767-L816):
  `heightLe_liftDeterminant_ratio` explicitly guards the determinant multipliers
  and the Hecke-value ratios against zero before cancellation. An inverse-zero
  counterexample does not apply to its stated hypotheses.
- [SelmerHypotheses.lean](https://github.com/leanprover-community/riemann-hypothesis/blob/f9db1db38bef7363accb37c41074459f41900a96/src/New/Congruences/GaloisRepresentations/SelmerHypotheses.lean#L239-L310):
  `IsTwistedLattice` requires the actual representation at an inertia element
  to be scalar and the scalar minus one to be a unit. For a cocycle z and
  scalar action a, subtracting the coboundary of (a−1)⁻¹z(γ) gives the unique
  normalized cocycle vanishing at γ. Thus counting normalized cocycles rather
  than classes is not itself a defect under this unit hypothesis.
- [DivisibleSelmerModules.lean](https://github.com/leanprover-community/riemann-hypothesis/blob/f9db1db38bef7363accb37c41074459f41900a96/src/Lib/GaloisRep/Main/DivisibleSelmerModules.lean):
  `divisibleSelmerLength` is the actual module length of the specified
  cocycles with divisible coefficients, not a constant assigned zero.
- [AllRanks.lean](https://github.com/leanprover-community/riemann-hypothesis/blob/f9db1db38bef7363accb37c41074459f41900a96/src/Lib/GaloisRep/Main/AllRanks.lean#L824-L850):
  use of classical epsilon to choose `galRep` is followed by an existence
  proof for a nonzero eigenform; choice alone is not a demonstrated gap.
- [TwistingTheorem.lean](https://github.com/leanprover-community/riemann-hypothesis/blob/f9db1db38bef7363accb37c41074459f41900a96/src/New/Congruences/Selmer/TwistingTheorem.lean#L453-L501):
  `exists_mFoldTwist_hasDivisibleSelmerLengthLe` depends on the actual
  simultaneous short-Selmer and small-Hecke-value twist theorem.
- [GeneralTheorem.lean](https://github.com/leanprover-community/riemann-hypothesis/blob/f9db1db38bef7363accb37c41074459f41900a96/src/New/Congruences/Selmer/GeneralTheorem.lean#L440-L486):
  the latter uses `exists_twistPolynomials` followed by a simultaneous
  roots-of-unity valuation bound. The uniformity of those two results,
  the actual crystalline conditions, and the attachment construction
  remain active falsification targets.

### Specific weakened contract: local annihilator versus characteristic polynomial

At a place off ℓ, the first conjunct of
[`PolyKillsAt`](https://github.com/leanprover-community/riemann-hypothesis/blob/f9db1db38bef7363accb37c41074459f41900a96/src/Lib/GaloisRep/Main/LocalConditions.lean)
requires P(A)=0, not P=det(XI−A).
For A=I₂ and P=(X−1)(X−2), the first is true and the second false:
P(A)=0 but det(XI−A)=(X−1)². This distinguishes the matrix
contracts, not the complete Galois representation hypotheses. The upstream
file itself explicitly documents the distinction.

The consequential consumers were checked rather than assuming the two
contracts are interchangeable:

- [`ellVal_det_sub_one_le_card_mul`](https://github.com/leanprover-community/riemann-hypothesis/blob/f9db1db38bef7363accb37c41074459f41900a96/src/New/Congruences/GaloisRepresentations/RowsAndColumnsFromLabels.lean#L92-L134)
  needs only that each characteristic root is an annihilator root, using
  `isRoot_of_isRoot_charpoly`. The determinant bound sums over actual
  characteristic roots with multiplicity.
- [`IsRepOfType.exists_inertia_isRoot_charpoly`](https://github.com/leanprover-community/riemann-hypothesis/blob/f9db1db38bef7363accb37c41074459f41900a96/src/New/Congruences/GaloisRepresentations/RowsAndColumnsFromLabels.lean#L521-L559)
  obtains one genuine characteristic root using the positive rank; it does
  not assert all label roots are characteristic roots.
- [`IsRepOfType.isMainSummandLike`](https://github.com/leanprover-community/riemann-hypothesis/blob/f9db1db38bef7363accb37c41074459f41900a96/src/New/Congruences/GaloisRepresentations/RowsAndColumnsFromLabels.lean#L607-L660)
  obtains full residual rank from one eigenvalue, tame Frobenius conjugation
  and the separately supplied distinct-orbit hypothesis. The scalar power
  comes from an annihilating polynomial and finite-type inertia.
- [`HasLiftTrace`](https://github.com/leanprover-community/riemann-hypothesis/blob/f9db1db38bef7363accb37c41074459f41900a96/src/New/Congruences/GaloisRepresentations/SelmerHypotheses.lean)
  asserts an actual trace identity at every Galois element. Its use in
  `DenominatorBound` is not inferred from equality to an annihilator.

The finite type, distinct orbit, attachment and trace identities remain
substantive obligations. The displayed elementary matrix does not satisfy
all their hypotheses, and therefore cannot be cited as a falsification of
the terminal proof.

No actual contradiction has been established in this slice.

## New executable audit

The dedicated **RH elaborated root graph** workflow attempts to restore the
exact project/Mathlib cache, check the explicit Mathlib RH proposition,
then traverse the actual elaborated constants reachable from
`riemannHypothesis`. Offline inspection uses a non-module Lean driver so
private imported theorem data is requested. It records type, value, and
inductive metadata edges separately, without expensive heuristic reductions.

The independent host parser rejects truncated streams, missing nodes,
unreachable injected nodes, theorem/definition/opaque constants without
visible values, and inconsistent visit counts. It reports unknown for an
unreached target in an incomplete graph. Axioms outside the three standard
axioms and unsafe/partial declarations are retained as trust flags.

An exact value-only dependency path to a suspicious definition is stronger
evidence than textual import reachability, but still does not show that a
violated intended contract was needed or that an inference is false.
A complete graph is not a declaration of mathematical validity, nor
independent kernel replay. The explicit proposition check shares the
loaded Mathlib environment; it does not replace independent Comparator.

Run the host-side controls:

```sh
python -m unittest discover -s tests -p test_rh_root_graph.py -v
python rh_root_graph.py root.jsonl.gz --output root-summary.json
```

The eight parser controls are local. The external Lean driver and full root
graph require the hosted workflow's actual completion; do not infer any
result from a queued, failed, timed-out, or truncated run.
