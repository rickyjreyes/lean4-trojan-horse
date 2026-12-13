# Condensed RH: adversarial audit of the critical quantitative reduction

**Verdict: no fatal flaw established in this inspected slice.** The original
archive's geometry counterexamples are scoped to that archive. The condensed
candidate uses a different analytic and determinant route, so the original
geometric-contract failures cannot be carried over by name or association.

The audit pins the [condensed candidate](https://github.com/leanprover-community/riemann-hypothesis/tree/f9db1db38bef7363accb37c41074459f41900a96)
and [TauCeti dependency](https://github.com/TauCetiProject/TauCeti/tree/1fb0789b2d6f20cffded6f99a9f4739c45dbb791).
It checks 23 Git blobs, 73 anchors, and the dependency lock. The receipt
distinguishes source evidence, independent arithmetic, removed-hypothesis
counterexamples, and unavailable kernel replay.

## Exact comparison certificate

For target dimension d, chosen rank n, main amount M, weighted remainder R,
size error E, and index budget per dimension I, the
[main inequality](https://github.com/leanprover-community/riemann-hypothesis/blob/f9db1db38bef7363accb37c41074459f41900a96/src/New/Reduction/MainInequality.lean#L93-L166)
uses the following comparison:

- d > 0, 7d/8 ≤ n ≤ d; M,E ≥ 0; I ≤ 45E/2.
- d(M − 3E) ≤ n(M − R + E) + 2dI.

Let S be the right side minus the left side of the second inequality. Then

    n(56E − R) = S + (d−n)M + (d−n)E
                   + 2d(45E/2−I) + 56E(n−7d/8).

Every term on the right is nonnegative. Since n > 0, R ≤ 56E.
The polynomial certificate in the receipt verifies this identity by exact
integer coefficient collection. Seven exact counterexamples each remove one
of the listed premises and demonstrate the conclusion can then fail. For
example, removing dimension positivity permits d=n=E=I=M=0, R=1.
**These are controls against weakened premises, not attacks on the actual
formalized theorem.** The source explicitly supplies those premises.

## Other consequential checks

| Obligation | Independent challenge | Result in inspected slice |
|---|---|---|
| Two-cutoff extraction | 3,456 rational valid cases; 2 isolated removed-premise counterexamples | No falsification. The positive place count and ratio constraint are explicit. |
| Finite-place determinant/index | 32 zero-determinant rejection tests | The actual Carries field requires a strictly positive lower bound on the determinant norm. |
| Product formula | 625 exact rational products, missing-prime and zero-multiplier controls | Full rational products equal one; the source excludes H=0 and uses extension to each p-adic field. |
| Landau residue sign | E(v) = −exp((3/4−1)v) has upper bound 0 and transform −1/(s−3/4) with residue −1 | A false implication if the real-residue sign is removed; the actual statement retains the sign. |
| Target/lift nontriviality | Inspect the dimension, injectivity and selected-volume requirements | Source references the nonzero-rank and chain-injectivity proofs and explicitly requires nonzero selected volumes. |

The factor 56 certificate establishes only the final comparison **conditional
on the actual mathematical estimates**. Source anchors do not certify the
mathematical validity of their proofs.

## Next falsification targets

The critical frontier is the substance of these estimates and constructions:

1. Theorem A: `span_short_integralRamified_eq_top` and
   `indexLe_normalizedPoincare`, especially the archimedean size and local
   divisibility estimates before their cancellation.
2. Theorem B: the nonzero dimension and near-full spanning bound, particularly
   the second-moment and near-isometry estimates.
3. Theorem C: the uniform lower bound from the chain determinant ratio and
   choice of local twists, including the actual height estimates.
4. `eventually_exists_data` and the zero-density theorem selecting a genuine
   quadratic twist.

A falsification must refute one of the actual assertions with its hypotheses,
not a version with a premise removed. Alternatively, a verified statement
mismatch or independent kernel rejection would constitute consequential
evidence. No such evidence is established by this audit.

## Reproduce

```sh
python rh_critical_reduction.py --git /path/to/condensed.git /path/to/tauceti.git
RH_CONDENSED_SNAPSHOT=/path/to/snapshot python -m unittest discover -s tests
```

The snapshot layout is `rh2/<candidate path>` and `tau/<dependency path>`.
No upstream build is run. All exact rational controls and source pins can be
replayed independently of the Lean build. The audit does not claim an
independent kernel replay, complete dependency coverage, or a final RH verdict.
